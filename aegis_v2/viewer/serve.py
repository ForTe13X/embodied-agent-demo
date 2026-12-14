"""Zero-dependency local HTTP server for the AEGIS-EMBODIED v2.3 Interactive Replay Studio."""
from __future__ import annotations

import functools
import http.server
import pathlib
import socketserver
import sys

VIEWER_DIR = pathlib.Path(__file__).resolve().parent


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8788
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(VIEWER_DIR))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        print(f"AEGIS-EMBODIED v2.3 Interactive Replay Studio -> http://127.0.0.1:{port}/index.html")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")


if __name__ == "__main__":
    main()
