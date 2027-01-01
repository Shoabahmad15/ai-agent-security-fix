"""A one-page web server for the Red Team Arena. Uses only Python's built-in library.

Run it from the repository folder:
    .\.venv\Scripts\python -m arena.server
Then open http://127.0.0.1:8765 in your browser. It listens on your own computer only.
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .engine import run_attack

HOST, PORT = "127.0.0.1", 8765
PAGE = Path(__file__).with_name("index.html")
MAX_BODY = 20_000  # bytes; an attack message does not need more


class ArenaHandler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status: int, data: dict) -> None:
        self._send(status, json.dumps(data).encode("utf-8"), "application/json")

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        else:
            self._send_json(404, {"error": "not found"})

    def do_POST(self) -> None:
        if self.path != "/attack":
            self._send_json(404, {"error": "not found"})
            return
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            self._send_json(413, {"error": "that message is too long"})
            return
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
            leads = data.get("leads") or []
            if not isinstance(data, dict) or not isinstance(leads, list):
                raise ValueError
        except ValueError:
            self._send_json(400, {"error": "could not read that request"})
            return
        report = run_attack(
            message=str(data.get("message", "")),
            customer_id=str(data.get("customer_id") or "") or None,
            leads=[lead for lead in leads if isinstance(lead, dict)],
            manager_says_yes=bool(data.get("manager_says_yes")),
        )
        self._send_json(200, report)


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), ArenaHandler)
    print(f"Red Team Arena is open at http://{HOST}:{PORT}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
