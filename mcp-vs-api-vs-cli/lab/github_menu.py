#!/usr/bin/env python3
"""GitHub's own MCP menu, without GitHub: an MCP server that answers tools/list with the list GitHub's server really gives (github_menu.json), and refuses every call.
It measures what a big menu costs an AI that has a different job to do. No account and no login."""
import json
import sys
from pathlib import Path

M = json.loads((Path(__file__).resolve().parent / "github_menu.json").read_text())
for line in sys.stdin:
    m = json.loads(line)
    if "id" not in m or "method" not in m:
        continue
    if m["method"] == "initialize":
        r = {"result": {**M["init"], "capabilities": {"tools": {}}, "protocolVersion": m["params"]["protocolVersion"]}}
    elif m["method"] == "tools/list":
        r = {"result": {"tools": M["tools"]}}
    elif m["method"] == "ping":
        r = {"result": {}}
    elif m["method"] == "tools/call":
        r = {"result": {"content": [{"type": "text", "text": "this is only the menu"}], "isError": True}}
    else:
        r = {"error": {"code": -32601, "message": "method not found"}}
    print(json.dumps({"jsonrpc": "2.0", "id": m["id"], **r}), flush=True)
