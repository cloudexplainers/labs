#!/usr/bin/env python3
"""The web server. For every visit it runs the live copy of shop.py, so a deploy or a flag shows at once.
   / is the checkout page, /price/CODE the price as text. server.py [port] [site]"""
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PORT, SITE = int(sys.argv[1]) if len(sys.argv) > 1 else 8080, sys.argv[2] if len(sys.argv) > 2 else "shop"
LIVE = os.environ.get("LIVE", os.path.expanduser("~/live"))


class Shop(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path)
        args = ["price", u.path.split("/")[-1]] if u.path.startswith("/price") else ["page", parse_qs(u.query).get("coupon", [""])[0]]
        r = subprocess.run([sys.executable, "-B", "shop.py", *args], cwd=f"{LIVE}/{SITE}", capture_output=True, text=True,
                           env={**os.environ, "FLAGS": f"{LIVE}/flags.json"})
        ok = r.returncode == 0
        body = r.stdout if ok else "500 error: " + r.stderr.strip().split("\n")[-1] + "\n"
        self.send_response(200 if ok else 500)
        self.send_header("Content-Type", f"text/{'html' if ok and args[0] == 'page' else 'plain'}; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *_):
        pass


ThreadingHTTPServer(("", PORT), Shop).serve_forever()
