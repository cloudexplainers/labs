#!/usr/bin/env python3
"""desk_mcp.py: the shop's MCP server. It hands an AI app a list of tools, and turns each tool call into a call to the shop's API.

Plain Python, so there is nothing to install. MCP messages are JSON, one per line, in on stdin and out on stdout.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import date
from urllib.parse import urlencode

API = os.environ.get("DESK_URL", "http://127.0.0.1:8100")
WHOLE = {"type": "integer"}
TEXT = {"type": "string"}


def tool(name, description, required=(), **props):
    return {"name": name, "description": description, "inputSchema": {"type": "object", "properties": props, "required": list(required)}}


TOOLS = [
    tool("list_orders", "List orders, oldest first, 50 orders a page",
         **{"from": {**TEXT, "description": "Placed on or after this date, YYYY-MM-DD"}, "to": {**TEXT, "description": "Placed on or before this date, YYYY-MM-DD"}, "status": {**TEXT, "enum": ["shipped", "delivered"]}, "page": {**WHOLE, "description": "Page number"}}),
    tool("show_order", "Show one order", ["id"], id={**WHOLE, "description": "Order number"}),
    tool("refund_order", "Refund part or all of an order. An order can be refunded once", ["id", "amount_cents", "reason"], id={**WHOLE, "description": "Order number"}, amount_cents={**WHOLE, "description": "Amount in cents"}, reason={**TEXT, "enum": ["late", "damaged", "other"]}),
]


if os.environ.get("DESK_SMART"):         # the same server after one change: it can pick the late orders itself, and it leaves out the fields nobody asked for
    TOOLS[0]["inputSchema"]["properties"]["more_than_days_late"] = {**WHOLE, "description": "Only orders delivered more than this many days after the promised date"}
    TOOLS[0]["description"] = "List orders, oldest first, 50 orders a page. Short rows; show_order has every field"
SHORT = ("id", "placed", "promised", "delivered", "status", "shipping_cents", "refunded_cents")


def late_orders(a):
    days, rows, n, pages = a.pop("more_than_days_late", None), [], 1, 1
    if days is None:
        text, bad = call("GET", "/orders?" + urlencode(a))
        r = json.loads(text)
        return (text, bad) if bad else (json.dumps({**r, "orders": [{k: o[k] for k in SHORT} for o in r["orders"]]}), False)
    a.pop("page", None)
    while n <= pages:
        text, bad = call("GET", "/orders?" + urlencode({**a, "page": n}))
        if bad:
            return text, bad
        r = json.loads(text)
        pages, n = r["pages"], n + 1
        rows += [{k: o[k] for k in SHORT} for o in r["orders"] if o["delivered"] and (date.fromisoformat(o["delivered"]) - date.fromisoformat(o["promised"])).days > days]
    return json.dumps({"count": len(rows), "orders": rows}), False


def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None, headers={"Content-Type": "application/json", "User-Agent": "desk-mcp"})
    try:
        return urllib.request.urlopen(req).read().decode(), False
    except urllib.error.HTTPError as e:
        return e.read().decode(), True


def run(name, a):
    if name == "list_orders" and os.environ.get("DESK_SMART"):
        return late_orders(a)
    if name == "list_orders":
        return call("GET", "/orders?" + urlencode(a))
    if name == "show_order":
        return call("GET", f"/orders/{a['id']}")
    if name == "refund_order":
        return call("POST", f"/orders/{a['id']}/refund", {"amount_cents": a["amount_cents"], "reason": a["reason"]})
    return "no such tool", True


for line in sys.stdin:
    m = json.loads(line)
    if "id" not in m or "method" not in m:
        continue
    if m["method"] == "initialize":
        r = {"protocolVersion": m["params"]["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "desk", "version": "1.0"}}
    elif m["method"] == "tools/list":
        r = {"tools": TOOLS}
    elif m["method"] == "tools/call":
        text, bad = run(m["params"]["name"], m["params"].get("arguments") or {})
        r = {"content": [{"type": "text", "text": text}], "isError": bad}
    elif m["method"] == "ping":
        r = {}
    else:
        print(json.dumps({"jsonrpc": "2.0", "id": m["id"], "error": {"code": -32601, "message": "method not found"}}), flush=True)
        continue
    print(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": r}), flush=True)
