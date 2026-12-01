"""Serve the local UAML browser client on IPv4 loopback."""

import argparse
import secrets
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import __version__
from .cli import SUCCESS_STATUSES, execute, parser
from .errors import UamlError
from .formats import json_bytes, parse_json
from .web_actions import ACTIONS, arguments

ASSETS = Path(__file__).with_name("web_assets")
STATIC = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.css": ("app.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
}
MAX_REQUEST_BYTES = 32 * 1024


class RequestParser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError("此操作的參數組合不正確。")


class WebServer(ThreadingHTTPServer):
    daemon_threads = False

    def __init__(self, repo, registry, port):
        self.repo = Path(repo).absolute()
        self.registry = Path(registry).absolute()
        self.token = secrets.token_urlsafe(32)
        self.assets = {path: ((ASSETS / filename).read_bytes(), content_type)
                       for path, (filename, content_type) in STATIC.items()}
        super().__init__(("127.0.0.1", port), WebHandler)
        self.hosts = {f"127.0.0.1:{self.server_port}", f"localhost:{self.server_port}"}

    def run_operation(self, request):
        name = request.get("action")
        if not isinstance(name, str) or name not in ACTIONS:
            raise ValueError("未知的操作。")
        if request.keys() - {"action", "values", "confirmed"}:
            raise ValueError("請求含有不支援的欄位。")
        operation = ACTIONS[name]
        if operation["writes"] and request.get("confirmed") is not True:
            raise PermissionError("請先確認這項寫入操作。")
        argv = arguments(operation, request.get("values", {}))
        args = parser(RequestParser).parse_args([
            f"--repo={self.repo}", f"--registry={self.registry}", "--json", *argv,
        ])
        return execute(args)


class WebHandler(BaseHTTPRequestHandler):
    timeout = 15

    def log_message(self, *_args):
        # Notes, paths, and the session token do not belong in request logs.
        pass

    def respond(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def reply(self, status, value):
        self.respond(status, json_bytes(value), "application/json; charset=utf-8")

    def problem(self, status, code, message):
        self.reply(status, {"status": code, "diagnostics": [{"code": code, "message": message}]})

    def local_request(self, *, api=False):
        hosts = self.headers.get_all("Host", [])
        if len(hosts) != 1 or hosts[0] not in self.server.hosts:
            self.problem(403, "WEB_HOST_DENIED", "請使用啟動時顯示的本機網址。")
            return False
        if api:
            origin = self.headers.get("Origin")
            token = self.headers.get("X-UAML-Token", "")
            if ((origin is not None and origin != f"http://{hosts[0]}") or
                    not token.isascii() or not secrets.compare_digest(token, self.server.token)):
                self.problem(403, "WEB_SESSION_DENIED", "工作階段已失效。請使用終端機印出的完整啟動網址。")
                return False
        return True

    def do_GET(self):
        if not self.local_request(api=self.path == "/api/config"):
            return
        if self.path == "/api/config":
            actions = {
                name: {
                    "group": op["group"], "title": op["title"], "description": op["description"], "writes": op["writes"],
                    "fields": [{key: value for key, value in field.items() if key != "argument"} for field in op["fields"]],
                }
                for name, op in ACTIONS.items()
            }
            self.reply(200, {"repo": str(self.server.repo), "registry": str(self.server.registry),
                             "version": __version__, "actions": actions})
        elif self.path in self.server.assets:
            body, content_type = self.server.assets[self.path]
            self.respond(200, body, content_type)
        else:
            self.problem(404, "WEB_NOT_FOUND", "找不到這個頁面。")

    def do_POST(self):
        if not self.local_request(api=True):
            return
        if self.path != "/api/run":
            self.problem(404, "WEB_NOT_FOUND", "找不到這個操作。")
            return
        if self.headers.get_content_type() != "application/json" or self.headers.get("Transfer-Encoding"):
            self.problem(415, "WEB_CONTENT_TYPE", "請傳送 JSON 表單。")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if not 0 < length <= MAX_REQUEST_BYTES:
            self.problem(413, "WEB_REQUEST_SIZE", "表單內容大小不正確。")
            return
        try:
            request = parse_json(self.rfile.read(length))
            result = self.server.run_operation(request)
        except TimeoutError:
            self.problem(408, "WEB_REQUEST_TIMEOUT", "讀取表單逾時。")
        except PermissionError as exc:
            self.problem(409, "WEB_CONFIRM_REQUIRED", str(exc))
        except ValueError as exc:
            self.problem(400, "COMMAND_INVALID", str(exc))
        except UamlError:
            self.problem(400, "COMMAND_INVALID", "表單的 JSON 格式不正確。")
        else:
            self.reply(200, {"ok": result["status"] in SUCCESS_STATUSES, "result": result})


def serve(repo, registry, port=8765, *, stop_requested=None):
    try:
        with WebServer(repo, registry, port) as server:
            # URL fragments are available to the browser script and stay out of HTTP requests.
            print(f"UAML Web UI: http://127.0.0.1:{server.server_port}/#session={server.token}", flush=True)
            try:
                if stop_requested is None:
                    server.serve_forever()
                else:
                    server.timeout = 0.25
                    while not stop_requested():
                        server.handle_request()
            except KeyboardInterrupt:
                pass
    except OSError as exc:
        print(f"Unable to start the local Web UI: {exc}", file=sys.stderr)
        return 1
    return 0
