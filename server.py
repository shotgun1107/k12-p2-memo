import json
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = 8080
APP_DIR = Path(__file__).resolve().parent
STATIC_ROUTES = {
    "/": ("text/html; charset=utf-8", (APP_DIR / "index.html").read_bytes()),
    "/style.css": ("text/css; charset=utf-8", (APP_DIR / "style.css").read_bytes()),
    "/healthz": ("application/json", b'{"ok":true}'),
}


class MemoHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_route()

    def do_HEAD(self):
        self.send_route()

    def send_route(self):
        path = self.path.partition("?")[0]
        if path == "/version":
            media_type = "application/json"
            body = json.dumps({"version": os.environ.get("K12_COMMIT", "local")}).encode("utf-8")
        elif path in STATIC_ROUTES:
            media_type, body = STATIC_ROUTES[path]
        else:
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", media_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command == "GET":
            self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", PORT), MemoHandler) as server:
        server.serve_forever()
