"""Session 7 — fetch JSON from a local server with a timeout.

http_request.py has no timeout and no status check. This script starts a
tiny HTTP server on 127.0.0.1 so the fetch works with no internet.

Run:
    python3 practice/session-07/fetch_json.py
"""

from __future__ import annotations

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import requests

PAYLOAD = {"lesson": "session-07", "ok": True, "items": ["timeout", "status", "json"]}
DEFAULT_TIMEOUT = 10


class LocalJsonHandler(BaseHTTPRequestHandler):
    """Serve one JSON document, a 404, and a slow path for timeout practice."""

    def do_GET(self) -> None:  # noqa: N802  (http.server uses this name)
        if self.path == "/data.json":
            body = json.dumps(PAYLOAD).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/slow.json":
            # Sleep longer than the short timeout used in the demo below.
            time.sleep(2)
            body = b'{"slow": true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_error(404, "not found")

    def log_message(self, format: str, *args: object) -> None:
        return


def fetch_json(url: str, timeout: float = DEFAULT_TIMEOUT) -> object:
    """GET url, fail on HTTP errors, and parse the JSON body."""
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    return response.json()


def start_local_server() -> tuple[ThreadingHTTPServer, str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), LocalJsonHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[:2]
    return server, f"http://{host}:{port}"


def main() -> None:
    server, base = start_local_server()
    try:
        data = fetch_json(f"{base}/data.json", timeout=DEFAULT_TIMEOUT)
        print("fetched:", data)

        try:
            fetch_json(f"{base}/missing.json", timeout=DEFAULT_TIMEOUT)
        except requests.HTTPError as exc:
            print("handled HTTP error:", exc.response.status_code)

        try:
            fetch_json(f"{base}/slow.json", timeout=0.3)
        except requests.Timeout:
            print("handled timeout: the slow path did not answer in time")

        try:
            fetch_json("http://127.0.0.1:1/no-server.json", timeout=DEFAULT_TIMEOUT)
        except requests.RequestException as exc:
            print("handled request error:", type(exc).__name__)
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
