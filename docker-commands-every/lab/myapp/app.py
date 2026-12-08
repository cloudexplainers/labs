"""Your app: a tiny web page that counts its visits in a file, /data/visits."""
import signal
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))   # stop at once when Docker asks

COUNT = Path("/data/visits")


class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        COUNT.parent.mkdir(exist_ok=True)
        n = int(COUNT.read_text()) + 1 if COUNT.exists() else 1
        COUNT.write_text(str(n))
        body = f"Hello from myapp! Visit number {n}\n".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


HTTPServer(("0.0.0.0", 8000), Page).serve_forever()
