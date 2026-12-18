#!/usr/bin/env python3
"""A tiny local MCP server for the tutorial's sandbox project: one tool, list_pantry, that reads pantry.json beside
this file and returns what is in the (made-up) kitchen pantry. Standard library only, stdio transport
(newline-delimited JSON-RPC 2.0), so nothing is downloaded and nothing leaves the machine.

Every request it receives is appended to calls.log beside it, so the lab can prove which tool the agent called."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PANTRY = HERE / "pantry.json"
LOG = HERE / "calls.log"
TOOLS = [{
    "name": "list_pantry",
    "description": "Lists every ingredient in the kitchen pantry right now, with how much is left.",
    "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
}]


def log(msg):
    with LOG.open("a") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {msg}\n")


def reply(mid, result=None, error=None):
    out = {"jsonrpc": "2.0", "id": mid}
    if error:
        out["error"] = error
    else:
        out["result"] = result
    sys.stdout.write(json.dumps(out) + "\n")
    sys.stdout.flush()


for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        msg = json.loads(line)
    except json.JSONDecodeError:
        continue
    method, mid = msg.get("method"), msg.get("id")
    log(f"{method} {json.dumps(msg.get('params', {}))[:200]}")
    if mid is None:          # a notification (notifications/initialized and the like): no answer
        continue
    if method == "initialize":
        reply(mid, {"protocolVersion": msg.get("params", {}).get("protocolVersion", "2025-06-18"),
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "pantry", "version": "1.0.0"}})
    elif method == "ping":
        reply(mid, {})
    elif method == "tools/list":
        reply(mid, {"tools": TOOLS})
    elif method == "tools/call":
        name = msg.get("params", {}).get("name")
        if name != "list_pantry":
            reply(mid, error={"code": -32602, "message": f"unknown tool {name}"})
            continue
        stock = json.loads(PANTRY.read_text())
        reply(mid, {"content": [{"type": "text", "text": json.dumps(stock, indent=1)}], "isError": False})
    else:
        reply(mid, error={"code": -32601, "message": f"method not found: {method}"})
