#!/usr/bin/env python3
"""Local dev server for debugging this site.

Usage:
    python scripts/serve.py            # default port 8742
    python scripts/serve.py 9000       # custom port
    python scripts/serve.py --port 9000 --no-browser

Serves the repo root, disables browser caching so edits show up on refresh,
and opens http://127.0.0.1:<port>/index.html in the default browser.
Ctrl+C to stop.
"""

import argparse
import os
import sys
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class NoCacheHandler(SimpleHTTPRequestHandler):
    """Static file handler with caching disabled for local debugging."""

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, fmt, *args):
        sys.stdout.write("  %s - %s\n" % (self.address_string(), fmt % args))


def main():
    parser = argparse.ArgumentParser(description="Run a local dev server for this site.")
    parser.add_argument("port_pos", nargs="?", type=int, help="port (default 8742)")
    parser.add_argument("--port", "-p", dest="port_opt", type=int, help="port (default 8742)")
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser")
    args = parser.parse_args()

    port = args.port_opt or args.port_pos or 8742

    os.chdir(ROOT)
    handler = NoCacheHandler
    handler.extensions_map.setdefault(".webp", "image/webp")
    handler.extensions_map.setdefault(".svg", "image/svg+xml")
    handler.extensions_map.setdefault(".json", "application/json")

    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    except OSError as e:
        sys.exit("error: cannot bind port %d (%s). Try another port, e.g. python scripts/serve.py %d"
                 % (port, e, port + 1))

    url = "http://127.0.0.1:%d/index.html" % server.server_address[1]
    print("HideSomething site dev server")
    print("  root : %s" % ROOT)
    print("  url  : %s" % url)
    print("  stop : Ctrl+C")

    if not args.no_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nserver stopped.")
        server.server_close()


if __name__ == "__main__":
    main()
