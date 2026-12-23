"""Session 7 — HTTP GET with a timeout, status check, and JSON parse.

http_request.py calls a placeholder URL, with no timeout and no status check.
This lesson starts a local HTTP server so the example runs without the internet.

Run:
    python3 lessons/06_http_json.py
"""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import requests

PAYLOAD = {"shop": "demo", "items": 4}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802  (http.server uses this name)
        if self.path == "/shop.json":
            body = json.dumps(PAYLOAD).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_error(404, "not found")

    def log_message(self, format: str, *args: object) -> None:
        # Keep the lesson output focused on the client, not the server access log.
        return


def fetch_json(url: str, timeout: float = 5.0) -> object:
    """GET url, fail on HTTP errors, and parse JSON."""
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    return response.json()


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[:2]
    try:
        ok_url = f"http://{host}:{port}/shop.json"
        print("ok:", fetch_json(ok_url))

        missing_url = f"http://{host}:{port}/missing.json"
        try:
            fetch_json(missing_url)
        except requests.HTTPError as exc:
            print("handled HTTP error:", exc.response.status_code)
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
