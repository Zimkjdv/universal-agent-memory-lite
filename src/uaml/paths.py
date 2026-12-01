import os
import re
import stat
from pathlib import Path, PureWindowsPath

from .errors import UamlError

WINDOWS_DEVICE_NAMES = {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$",
                        *(prefix + digit for prefix in ("COM", "LPT") for digit in "123456789¹²³")}


def relative_path(value: str) -> str:
    if (not isinstance(value, str) or not value or "\\" in value
            or PureWindowsPath(value).drive or value.startswith("/")
            or any(part in ("", ".", "..") for part in value.split("/"))
            or re.search(r'[\x00-\x1f<>:"|?*]', value)):
        raise UamlError("UNSAFE_PATH", "Expected a portable relative path within its root.")
    for part in value.split("/"):
        stem = part.partition(".")[0].rstrip(" ").upper()
        if part.endswith((" ", ".")) or stem in WINDOWS_DEVICE_NAMES:
            raise UamlError("UNSAFE_PATH", "Path contains a Windows reserved name.")
    return value


def inside(root: Path, relative: str) -> Path:
    relative_path(relative)
    root = root.resolve()
    target = root.joinpath(*relative.split("/"))
    try:
        target.resolve().relative_to(root)
    except (ValueError, OSError, RuntimeError) as exc:
        raise UamlError("UNSAFE_PATH", "Path or filesystem link leaves its allowed root.") from exc
    return target


def unlinked_directory(root: Path, relative: str) -> Path:
    """Keep a managed subtree rooted in ordinary directories."""
    target = inside(root, relative)
    current = root.resolve()
    for part in relative.split("/"):
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError:
            break
        except OSError as exc:
            raise UamlError("READ_FAILED", "Cannot inspect the authorized directory path.") from exc
        if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise UamlError("UNSAFE_PATH", "The authorized directory and its parents must be ordinary directories.")
    return target


def unlinked_file(root: Path, relative: str) -> Path:
    """Require ordinary parents and a single-link regular file, if it exists."""
    directory, _, name = relative_path(relative).rpartition("/")
    parent = unlinked_directory(root, directory) if directory else root.resolve()
    path = parent / name
    try:
        info = path.lstat()
    except FileNotFoundError:
        return path
    except PermissionError as exc:
        raise UamlError("READ_DENIED", "Cannot inspect a managed file.") from exc
    except OSError as exc:
        raise UamlError("READ_FAILED", "Cannot inspect a managed file.") from exc
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise UamlError("UNSAFE_PATH", "The managed path must be an ordinary file with a single link.")
    return path


def local_key(path: Path) -> str:
    return os.path.normcase(str(path.resolve()))


def registry_location(explicit: str | None) -> Path:
    if explicit:
        return Path(os.path.abspath(Path(explicit).expanduser()))
    if os.environ.get("UAML_HOME"):
        return Path(os.path.abspath(Path(os.environ["UAML_HOME"]).expanduser())) / "registry.json"
    if os.name == "nt":
        import ctypes
        buffer = ctypes.create_unicode_buffer(32768)
        # CSIDL_LOCAL_APPDATA; consult Windows instead of constructing a user path.
        if ctypes.windll.shell32.SHGetFolderPathW(None, 0x1C, None, 0, buffer) != 0:
            raise UamlError("REGISTRY_UNAVAILABLE", "Windows local application data is unavailable.")
        return Path(buffer.value) / "UAML" / "registry.json"
    base = Path(os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local/share")))
    return base.expanduser().resolve() / "uaml" / "registry.json"


def require_local_registry(path: Path, repository_root: Path) -> None:
    try:
        path.resolve().relative_to(repository_root.resolve())
    except ValueError:
        return
    raise UamlError("REGISTRY_IN_REPOSITORY", "Keep the private registry outside the Git repository.")


def require_private_registry(path: Path) -> None:
    """Do not allow even an explicit Registry path into another repo or Vault."""
    for parent in path.resolve().parents:
        if (parent / ".git").exists():
            raise UamlError("REGISTRY_IN_REPOSITORY", "Keep the private registry outside all Git repositories.")
        if (parent / ".uaml/vault.yaml").exists():
            raise UamlError("REGISTRY_IN_VAULT", "Keep the machine-specific registry outside the portable Vault.")
    try:
        home = path.parent.lstat()
    except FileNotFoundError:
        return
    except OSError as exc:
        raise UamlError("READ_FAILED", "Cannot inspect the private Registry home.") from exc
    if not stat.S_ISDIR(home.st_mode) or getattr(home, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise UamlError("UNSAFE_PATH", "The private Registry home must be an ordinary directory.")
