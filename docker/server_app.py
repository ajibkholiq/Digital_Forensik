#!/usr/bin/env python3
"""Web server layanan internal yang mencatat request HTTP ke access.log."""

from datetime import datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

LOG_PATH = Path("/var/log/forensik/access.log")
WEB_ROOT = "/var/www/html"


class ForensicHTTPHandler(SimpleHTTPRequestHandler):
    """Handler HTTP dengan pencatatan log terstruktur ke access.log."""

    def log_message(self, format: str, *args) -> None:
        timestamp = datetime.now().astimezone().strftime("%d/%b/%Y:%H:%M:%S %z")
        client_ip = self.headers.get("X-Forwarded-For", self.client_address[0])
        user_agent = self.headers.get("User-Agent", "-")
        message = format % args
        line = f'{client_ip} - - [{timestamp}] "{message}" "-" "{user_agent}"\n'
        with LOG_PATH.open("a", encoding="utf-8") as fh:
            fh.write(line)


def main() -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_PATH.touch(exist_ok=True)
    handler = partial(ForensicHTTPHandler, directory=WEB_ROOT)
    server = ThreadingHTTPServer(("0.0.0.0", 8080), handler)
    print("Web server layanan internal berjalan di port 8080...", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
