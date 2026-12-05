from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import json

from src.calculator import Calculator


class CalculatorHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode())
            return

        if parsed.path == "/add":
            params = parse_qs(parsed.query)

            try:
                a = int(params["a"][0])
                b = int(params["b"][0])
                result = Calculator.add(a, b)
            except (KeyError, ValueError, IndexError):
                self.send_error(400, "Invalid parameters")
                return

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"result": result}).encode())
            return

        self.send_error(404, "Not found")


if name == "main":
    server = HTTPServer(("0.0.0.0", 8080), CalculatorHandler)
    server.serve_forever()
