"""A small customer API for the n8n lab.

GET  /customers/<id>   the customer's record as JSON (404 if there is none)
POST /admin/fail       {"times": N}: the next N lookups answer 500, as a real outage would (0 ends it)
Every request is logged, so `docker compose logs customers` shows what n8n asked for.
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CUSTOMERS = {
    "C-1001": {"id": "C-1001", "tier": "vip", "since": 2021, "email": "c1001@example.com"},
    "C-1002": {"id": "C-1002", "tier": "standard", "since": 2025, "email": "c1002@example.com"},
    "C-1003": {"id": "C-1003", "tier": "vip", "since": 2019, "email": "c1003@example.com"},
    "C-1004": {"id": "C-1004", "tier": "standard", "since": 2026, "email": "c1004@example.com"},
}
state = {"fail": 0}


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if not self.path.startswith("/customers/"):
            return self.reply(404, {"error": "not found"})
        if state["fail"] > 0:
            state["fail"] -= 1
            return self.reply(500, {"error": "database unavailable"})
        cid = self.path.rsplit("/", 1)[-1]
        if cid not in CUSTOMERS:
            return self.reply(404, {"error": f"no customer {cid}"})
        self.reply(200, CUSTOMERS[cid])

    def do_POST(self):
        if self.path != "/admin/fail":
            return self.reply(404, {"error": "not found"})
        size = int(self.headers.get("Content-Length") or 0)
        times = int(json.loads(self.rfile.read(size) or b"{}").get("times", 0))
        state["fail"] = max(0, times)
        self.reply(200, {"failing_next": state["fail"]})

    def log_message(self, fmt, *args):
        print(f"{self.command} {self.path} -> {args[1] if len(args) > 1 else ''}", flush=True)


ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
