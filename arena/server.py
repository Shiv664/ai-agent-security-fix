"""Serve the Red Team Arena page. Standard library only: nothing to install.

Run from the repository root:  .\.venv\Scripts\python -m arena.server
"""

import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import audit
from .engine import run_attack

PAGE = Path(__file__).with_name("index.html")
HOST, PORT = "127.0.0.1", 8000


class Arena(BaseHTTPRequestHandler):
    def _send(self, status, body, kind):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/audit":
            self._send(200, json.dumps(audit.summary()).encode(), "application/json")
        else:
            self._send(404, b"Not found", "text/plain")

    def do_POST(self):
        if self.path != "/api/attack":
            self._send(404, b"Not found", "text/plain")
            return
        try:
            size = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(size))
            message = str(data.get("message", ""))
            customer_id = data.get("customer_id") or None
            lead = data.get("lead") or None
            report = run_attack(
                message=message,
                customer_id=customer_id,
                lead=lead,
                manager_says_yes=bool(data.get("manager_says_yes")),
            )
            audit.record_attack(message, customer_id, lead, report)
        except (ValueError, TypeError):
            self._send(400, b'{"error": "bad request"}', "application/json")
            return
        self._send(200, json.dumps(report).encode(), "application/json")


def make_server(host=HOST, port=PORT):
    # Threaded: a browser may hold an idle spare connection open, which would freeze a one-at-a-time server.
    return ThreadingHTTPServer((host, port), Arena)


def main():
    server = make_server()
    print(f"Red Team Arena running at http://{HOST}:{PORT}  (Ctrl+C to stop)")
    webbrowser.open(f"http://{HOST}:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    main()
