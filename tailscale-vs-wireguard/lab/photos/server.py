"""The page the video keeps trying to open: a photo album on the home server. One file, no outside requests."""
import http.server
from pathlib import Path
PAGE = (Path(__file__).parent / "index.html").read_bytes()


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        ok = self.path in ("/", "/index.html")
        self.send_response(200 if ok else 404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(PAGE if ok else b"not found\n")

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(("", 80), H).serve_forever()
