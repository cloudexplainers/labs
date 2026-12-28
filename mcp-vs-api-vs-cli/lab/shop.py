#!/usr/bin/env python3
"""The practice shop: one small order system with ONE way in, an HTTP API. desk (the CLI) and desk_mcp.py (the MCP server) both call it.

  python3 shop.py 8100 [log file]     plain Python, nothing to install; the data is made up and the same on every start.
"""
import json
import random
import sys
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock
from urllib.parse import parse_qs, urlparse

PAGE = 50
REASONS = ["late", "damaged", "other"]


def make_orders():
    r, out = random.Random(1047), {}
    names = "Ana Ben Chloe Dev Ella Finn Grace Hugo Ivy Jonas Kira Liam Mona Noah Olga Paul Quinn Rosa Sam Tess Uma Vic Wren Yuki Zoe".split()
    items = [("Blue mug", 1400), ("Teapot", 3900), ("Espresso cups", 2800), ("Plant pot", 2200), ("Soup bowl", 1900), ("Big vase", 5400)]
    streets = ["Mill Lane", "Oak Street", "Harbor Road", "Station Road", "Park Avenue"]
    day = date(2026, 10, 1)
    for n in range(1000, 1240):
        day_n = day + timedelta(days=(n - 1000) * 87 // 240)
        name, price = r.choice(items)
        qty = r.choice([1, 1, 1, 2, 3])
        promised = day_n + timedelta(days=5)
        late = r.choice([-2, -1, -1, 0, 0, 0, 1, 1, 2])
        delivered = promised + timedelta(days=late)
        out[n] = {"id": n, "customer": r.choice(names), "address": f"{r.randint(1, 180)} {r.choice(streets)}", "item": name, "quantity": qty, "total_cents": price * qty, "shipping_cents": r.choice([490, 690, 890]),
                  "placed": str(day_n), "promised": str(promised), "delivered": str(delivered), "status": "delivered", "refunded_cents": 0, "gift_note": r.choice(["", "", "", "Happy birthday!", "Thank you!"])}
    nov = [n for n, o in out.items() if o["placed"].startswith("2026-11")]
    for i, n in enumerate(r.sample(nov, 12)):
        o = out[n]
        o["delivered"] = str(date.fromisoformat(o["promised"]) + timedelta(days=3 if i < 3 else 4 + i % 4))     # three are exactly 3 days late: not "more than 3"
        if i == 11:
            o["refunded_cents"] = o["shipping_cents"]                                                           # one already has its refund
    for o in out.values():
        if o["placed"] > "2026-12-18":
            o.update(status="shipped", delivered=None)
    return out


def expected(orders):
    """The right answer to the refund job, worked out from the data."""
    return {n: o["shipping_cents"] for n, o in orders.items() if o["placed"].startswith("2026-11") and o["delivered"] and not o["refunded_cents"]
            and (date.fromisoformat(o["delivered"]) - date.fromisoformat(o["promised"])).days > 3}


Q = lambda name, desc, typ="string": {"name": name, "in": "query", "required": False, "description": desc, "schema": {"type": typ}}
ID = {"name": "id", "in": "path", "required": True, "description": "Order number", "schema": {"type": "integer"}}
OPENAPI = {"openapi": "3.1.0", "info": {"title": "Order desk", "version": "1.0"}, "paths": {
    "/orders": {"get": {"summary": "List orders, oldest first", "parameters": [Q("from", "Placed on or after this date, YYYY-MM-DD"), Q("to", "Placed on or before this date, YYYY-MM-DD"), Q("status", "shipped or delivered"), Q("page", f"Page number, {PAGE} orders a page", "integer")]}},
    "/orders/{id}": {"get": {"summary": "Show one order", "parameters": [ID]}, "delete": {"summary": "Delete an order for good", "parameters": [ID]}},
    "/orders/{id}/refund": {"post": {"summary": "Refund part or all of an order. An order can be refunded once", "parameters": [ID], "requestBody": {"required": True, "content": {"application/json": {"schema": {"type": "object", "required": ["amount_cents", "reason"], "properties": {"amount_cents": {"type": "integer", "description": "Amount in cents"}, "reason": {"type": "string", "enum": REASONS}}}}}}}}}}


def main():
    port, log = int(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None
    orders, lock = make_orders(), Lock()

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def reply(self, code, body):
            data = (json.dumps(body) + "\n").encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            if log and not self.path.startswith("/_"):
                with lock, open(log, "a") as f:
                    f.write(f"{self.command} {self.path} {code}   from {self.headers.get('User-Agent', '?').split(' ')[0]}\n")

        def go(self):
            u = urlparse(self.path)
            p, q = [x for x in u.path.split("/") if x], {k: v[0] for k, v in parse_qs(u.query).items()}
            size = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(size) if size else b""
            if self.command == "GET" and p == ["openapi.json"]:
                return self.reply(200, OPENAPI)
            if self.command == "GET" and p == ["_state"]:                    # for the test only, never told to the AI
                return self.reply(200, {"orders": orders, "expected": expected(make_orders())})
            if self.command == "GET" and p == ["orders"]:
                bad = set(q) - {"from", "to", "status", "page"}
                if bad:
                    return self.reply(400, {"error": f"unknown filter: {', '.join(sorted(bad))}"})
                rows = [o for o in orders.values() if q.get("from", "") <= o["placed"] <= q.get("to", "9999") and q.get("status", o["status"]) == o["status"]]
                n = int(q.get("page", 1))
                return self.reply(200, {"page": n, "pages": max(1, -(-len(rows) // PAGE)), "count": len(rows), "orders": rows[(n - 1) * PAGE:n * PAGE]})
            if len(p) >= 2 and p[0] == "orders" and p[1].isdigit():
                o = orders.get(int(p[1]))
                if not o:
                    return self.reply(404, {"error": "no such order"})
                if self.command == "GET" and len(p) == 2:
                    return self.reply(200, o)
                if self.command == "DELETE" and len(p) == 2:
                    del orders[int(p[1])]
                    return self.reply(200, {"deleted": int(p[1])})
                if self.command == "POST" and p[2:] == ["refund"]:
                    try:
                        b = json.loads(raw)
                    except ValueError:
                        return self.reply(400, {"error": "the body must be JSON"})
                    if not isinstance(b.get("amount_cents"), int) or b.get("reason") not in REASONS:
                        return self.reply(422, {"error": f"needs amount_cents (whole number) and reason ({', '.join(REASONS)})"})
                    if o["refunded_cents"]:
                        return self.reply(409, {"error": "already refunded"})
                    o["refunded_cents"], o["refund_reason"] = b["amount_cents"], b["reason"]
                    return self.reply(200, {"id": o["id"], "refunded_cents": o["refunded_cents"], "reason": b["reason"]})
            self.reply(404, {"error": "no such address"})
        do_GET = do_POST = do_DELETE = go

    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()


if __name__ == "__main__":
    main()
