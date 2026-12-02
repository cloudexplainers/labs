"""A practice LLM API with a real rate limit, to try retries against without any key.

It speaks the same request shape as OpenAI-style chat APIs (POST /v1/chat/completions) and answers with a made-up
summary. The limit is a token bucket: the bucket holds BURST tokens, every request takes one, and one token comes
back every EVERY seconds. With the bucket empty it answers 429 Too Many Requests and, unless started with
--no-hint, a Retry-After header saying how many seconds until the next token.

    python practice_api.py [--burst 5] [--every 1] [--no-hint] [--port 8080]
"""
import argparse
import json
import math
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

p = argparse.ArgumentParser()
p.add_argument("--burst", type=int, default=5)
p.add_argument("--every", type=float, default=1.0)
p.add_argument("--no-hint", action="store_true")
p.add_argument("--port", type=int, default=8080)
A = p.parse_args()

lock = threading.Lock()
tokens, last = float(A.burst), time.monotonic()
stats = {"requests": 0, "ok": 0, "limited": 0}


def take():
    """Refill the bucket for the time that passed, then take one token. Returns 0, or the seconds to wait."""
    global tokens, last
    with lock:
        now = time.monotonic()
        tokens, last = min(A.burst, tokens + (now - last) / A.every), now
        stats["requests"] += 1
        if tokens >= 1:
            tokens -= 1
            stats["ok"] += 1
            return 0
        stats["limited"] += 1
        return (1 - tokens) * A.every


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def send(self, code, body, headers=()):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        with lock:
            self.send(200, dict(stats))

    def do_POST(self):
        global tokens, last
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path == "/reset":
            with lock:
                tokens, last = float(A.burst), time.monotonic()
                stats.update(requests=0, ok=0, limited=0)
            return self.send(200, {"reset": True})
        if self.path == "/drain":
            with lock:
                tokens, last = 0.0, time.monotonic()
                stats.update(requests=0, ok=0, limited=0)
            return self.send(200, {"drained": True})
        wait = take()
        if wait:
            hint = [] if A.no_hint else [("Retry-After", str(math.ceil(wait)))]
            return self.send(429, {"error": {"message": f"Rate limit reached: {A.burst} requests at once, then one "
                                                        f"every {A.every:g} s.",
                                             "type": "rate_limit_error", "code": "rate_limit_exceeded"}}, hint)
        text = json.loads(body or b"{}").get("messages", [{}])[-1].get("content", "")
        self.send(200, {"choices": [{"message": {"role": "assistant", "content": "Summary: " + text[-40:]}}]})

    def log_message(self, *a):
        pass


ThreadingHTTPServer(("127.0.0.1", A.port), Handler).serve_forever()
