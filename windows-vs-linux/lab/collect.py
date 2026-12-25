#!/usr/bin/env python3
"""Takes results from the PCs over the lab's bridge (runs on os-lab): serves /lab/share, and saves what a PC POSTs to /name in /lab/raw/name."""
import http.server, os, re
from pathlib import Path


class H(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        name = re.sub(r"[^A-Za-z0-9._-]", "_", self.path.strip("/"))
        Path("/lab/raw", name).write_bytes(self.rfile.read(int(self.headers["Content-Length"])))
        self.send_response(200); self.end_headers(); self.wfile.write(b"saved\n")


os.makedirs("/lab/share", exist_ok=True); os.chdir("/lab/share")
http.server.ThreadingHTTPServer(("10.77.0.1", 8000), H).serve_forever()
