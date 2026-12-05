from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import json
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from calculator import add  # noqa: E402


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/health":
            self._json(200, {"status": "ok"})
            return

        if path == "/add":
            qs = parse_qs(parsed.query)
            try:
                a = float(qs["a"][0])
                b = float(qs["b"][0])
                result = add(a, b)
                self._json(200, {"result": result})
            except (KeyError, ValueError, TypeError):
                self._json(400, {"error": "invalid numbers"})
            return

        self._json(404, {"error": "not found"})

    def _json(self, code, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        return


def run(port=8080):
    server = HTTPServer(("0.0.0.0", port), Handler)
    print(f"Server started on 0.0.0.0:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()
