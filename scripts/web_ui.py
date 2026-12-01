"""Manage this checkout's Windows background Web UI."""

import argparse
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
import time
import webbrowser


ROOT = Path(__file__).resolve().parents[1]
# A kernel event is local to the Windows session and disappears after the
# last handle closes. The checkout key keeps separate clones independent.
EVENT_NAME = "Local\\UAML.WebUI." + sha256(os.fsencode(os.path.normcase(ROOT))).hexdigest()
ERROR_FILE_NOT_FOUND = 2
ERROR_ALREADY_EXISTS = 183
EVENT_MODIFY_STATE = 0x0002
SYNCHRONIZE = 0x00100000
WAIT_OBJECT_0 = 0
WAIT_TIMEOUT = 258
STOP_TIMEOUT = 20
URL_PREFIX = "UAML Web UI: "

if os.name == "nt":
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateEventW.argtypes = (wintypes.LPVOID, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR)
    kernel.CreateEventW.restype = wintypes.HANDLE
    kernel.OpenEventW.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR)
    kernel.OpenEventW.restype = wintypes.HANDLE
    kernel.SetEvent.argtypes = (wintypes.HANDLE,)
    kernel.SetEvent.restype = wintypes.BOOL
    kernel.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    kernel.WaitForSingleObject.restype = wintypes.DWORD
    kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
    kernel.CloseHandle.restype = wintypes.BOOL


@contextmanager
def stop_event(*, create=False):
    ctypes.set_last_error(0)
    if create:
        handle = kernel.CreateEventW(None, True, False, EVENT_NAME)
    else:
        handle = kernel.OpenEventW(EVENT_MODIFY_STATE | SYNCHRONIZE, False, EVENT_NAME)
    error = ctypes.get_last_error()
    if not handle and (create or error != ERROR_FILE_NOT_FOUND):
        raise ctypes.WinError(error)
    try:
        yield None if create and error == ERROR_ALREADY_EXISTS else handle
    finally:
        if handle:
            kernel.CloseHandle(handle)


def stop_requested(handle):
    state = kernel.WaitForSingleObject(handle, 0)
    if state == WAIT_TIMEOUT:
        return False
    if state != WAIT_OBJECT_0:
        raise ctypes.WinError(ctypes.get_last_error())
    return True


def serve_in_background():
    try:
        from uaml.errors import UamlError
        from uaml.paths import registry_location
        from uaml.web import serve
    except ModuleNotFoundError as exc:
        print(f"{exc}. Install UAML in the project .venv. See docs/guides/INSTALL.md.", file=sys.stderr)
        return 1

    with stop_event(create=True) as handle:
        if not handle:
            print("UAML Web UI is already running for this checkout. Use stop.bat before restarting.", file=sys.stderr)
            return 1
        try:
            return serve(ROOT, registry_location(None), port=0, stop_requested=lambda: stop_requested(handle))
        except UamlError as exc:
            print(f"{exc.code}: {exc}", file=sys.stderr)
            return 1


def start(*, open_browser):
    process = subprocess.Popen(
        [sys.executable, "-I", "-X", "utf8", "-u", str(Path(__file__).resolve()), "serve"],
        cwd=ROOT,
        creationflags=subprocess.CREATE_NO_WINDOW,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
    )
    # The server emits the session URL after binding. Keep it in the process
    # pipe so the launcher can open the browser without storing a token file.
    with process.stdout:
        for line in process.stdout:
            if line.startswith(URL_PREFIX + "http://127.0.0.1:"):
                url = line.removeprefix(URL_PREFIX).strip()
                break
            print(line, end="", file=sys.stderr)
        else:
            return process.wait() or 1

    print(URL_PREFIX + url, flush=True)
    if open_browser and not webbrowser.open(url, new=2):
        print("The Web UI is running. Open the URL above in your browser.", file=sys.stderr)
        return 1
    return 0


def stop():
    with stop_event() as handle:
        if not handle:
            print("UAML Web UI is not running for this checkout.")
            return 0
        if not kernel.SetEvent(handle):
            raise ctypes.WinError(ctypes.get_last_error())

    # Release this script's handle before checking for the server's exit.
    # A new instance may already own an unsignaled event by then.
    deadline = time.monotonic() + STOP_TIMEOUT
    while time.monotonic() < deadline:
        with stop_event() as handle:
            if not handle or not stop_requested(handle):
                print("UAML Web UI stopped.")
                return 0
        time.sleep(0.1)
    print("UAML Web UI is finishing requests. Run stop.bat again to check.", file=sys.stderr)
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("start", "stop", "serve"))
    parser.add_argument("--no-browser", action="store_true", help="print the session URL without opening a browser")
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("The batch launchers require Windows.")
    try:
        if args.action == "start":
            return start(open_browser=not args.no_browser)
        if args.action == "stop":
            return stop()
        return serve_in_background()
    except OSError as exc:
        print(f"Unable to {args.action} the Web UI: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
