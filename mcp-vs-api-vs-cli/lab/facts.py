#!/usr/bin/env python3
"""Runs the shop's three doors by hand, sums up the Claude Code runs (runs.json, context/) and writes ../demo_output.json, with the sentences we quote from other people's pages (read 2026-12-27)."""
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

LAB = Path(__file__).resolve().parent
PORT = 8100
ENV = {**os.environ, "DESK_URL": f"http://localhost:{PORT}", "PATH": f"{LAB}:{os.environ['PATH']}", "no_proxy": "localhost,127.0.0.1", "COLUMNS": "100"}
D = {}


def sh(key, cmd, note=None, env=None):
    p = subprocess.run(["bash", "-c", cmd], cwd=LAB, env={**ENV, **(env or {})}, capture_output=True, text=True, timeout=60)
    D[key] = {"cmd": cmd, "out": (p.stdout + p.stderr).strip(), **({"note": note} if note else {})}
    return D[key]["out"]


def rpc(*calls):
    """The lines an AI app sends to an MCP server: hello, then each call. Prints the answers' text."""
    msgs = [{"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "lab", "version": "1"}}}, {"jsonrpc": "2.0", "method": "notifications/initialized"}]
    msgs += [{"jsonrpc": "2.0", "id": i + 1, "method": m, "params": p} for i, (m, p) in enumerate(calls)]
    return "printf '%s\\n' " + " ".join("'" + json.dumps(m) + "'" for m in msgs) + " | python3 desk_mcp.py | tail -n +2"


log = Path(tempfile.mkdtemp()) / "shop.log"
shop = subprocess.Popen([sys.executable, str(LAB / "shop.py"), str(PORT), str(log)])
try:
    for _ in range(50):
        try:
            urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f"http://localhost:{PORT}/orders/1000")
            break
        except OSError:
            time.sleep(0.1)
    sh("versions", "python3 --version; curl --version | head -1 | cut -d' ' -f1-2")
    sh("api_wrong", "curl localhost:8100/order/1047", "one letter missing: /order instead of /orders")
    sh("cli_help", "desk --help")
    sh("cli_show", "desk show 1047")
    menu = sh("mcp_menu", rpc(("tools/list", {})) + " | python3 -c \"import json, sys; [print(t['name'], '-', t['description']) for t in json.load(sys.stdin)['result']['tools']]\"", "the three tools our MCP server offers. There is no delete tool: we left it out")
    log.write_text("")
    sh("three_api", "curl localhost:8100/orders/1047")
    sh("three_cli", "desk show 1047")
    sh("three_mcp", rpc(("tools/call", {"name": "show_order", "arguments": {"id": 1047}})))
    D["shop_log"] = {"cmd": "cat shop.log", "out": re.sub(r"curl/\S+", "curl", log.read_text().strip()), "note": "the shop's own log after asking for order 1047 once through each door; curl's version number left out"}
    big = sh("list_before", rpc(("tools/call", {"name": "list_orders", "arguments": {"from": "2026-11-01", "to": "2026-11-30"}})) + " | wc -c", "page 1 of 2, in characters")
    sh("smart_menu", rpc(("tools/list", {})) + " | grep -o 'more_than_days_late.*promised date'", "the one new line on the menu", {"DESK_SMART": "1"})
    small = sh("list_after", rpc(("tools/call", {"name": "list_orders", "arguments": {"from": "2026-11-01", "to": "2026-11-30", "more_than_days_late": 3}})), "every late November order, short rows. 1104 already has its refund", {"DESK_SMART": "1"})
    assert json.loads(json.loads(small)["result"]["content"][0]["text"])["count"] == 9
finally:
    shop.terminate()
assert len(menu.split("\n")) == 3 and "delete" not in menu
skill = (LAB / "skill/desk/SKILL.md").read_text()
D["skill"] = {"cmd": "cat .claude/skills/desk/SKILL.md", "out": skill.strip()}

# ------------------------------------------------------------------ what Claude Code did
R = json.loads((LAB / "runs.json").read_text())


def group(job, door):
    return [v for k, v in sorted(R.items()) if k.startswith(f"{job}/{door}/")]


def mid(rows, f):
    return statistics.median(f(r) for r in rows)


rows, scored = [], 0
for job in ("lookup", "refunds"):
    for door in ("api", "cli", "skill", "mcp", "mcp_all", "mcp_shell", "mcp_smart", "mcp_menu", "mcp_menu_all"):
        g = group(job, door)
        if not g:
            continue
        assert len(g) == 8 and all(r["right"] for r in g), (job, door)
        scored += len(g)
        rows.append({"job": job, "door": door, "right": f"{len(g)} of {len(g)}", "tokens_added": round(mid(g, lambda r: r["context_end"] - r["context_start"])), "seconds": round(mid(g, lambda r: r["wall_s"]), 1), "list_price_usd": round(mid(g, lambda r: r["usd"]), 4)})
D["runs"] = {"cmd": "python3 duel.py run && python3 duel.py table", "out": rows, "scored": scored, "all_runs": len(R),
             "note": "Claude Code 2.1.352 with Sonnet 5.6, 8 runs each, middle values. tokens_added: how much bigger Claude's context was at the end of the job than at its start, so what it read and wrote for this job. seconds: start to finish. "
                     "Doors: api = curl and the API's description; cli = desk; skill = desk plus a one-page skill file; mcp = our MCP server with tool search on, as Claude Code comes; mcp_all = every tool loaded at the start; mcp_shell = MCP plus a shell; mcp_smart = the improved MCP server; mcp_menu / mcp_menu_all = GitHub's 47 tools connected as well"}
assert scored == 128
ask = re.search(r'"refunds": \("shop", "(.*?)"\)', (LAB / "duel.py").read_text()).group(1)
D["claude_run"] = {"cmd": 'claude -p "The shop\'s order system has a command-line tool called desk. It is installed. ' + ask + '"', "ask": ask.split(" Skip any")[0], "out": group("refunds", "skill")[0]["answer"], "note": "run refunds/skill/0; the video shows the first sentence of the job"}
D["who_read_first"] = {"cmd": "count the first step of the lookup runs", "out": {"cli runs that opened --help first": sum("--help" in r["steps"][0]["input"] for r in group("lookup", "cli")), "api runs that opened the description first": sum("openapi.json" in r["steps"][0]["input"] for r in group("lookup", "api")), "of": 8}}
D["orders_read"] = {"cmd": "what the refund runs asked for", "out": {"november orders": 83, "to refund": 8, "total refunded": "$57.20", "mcp runs that brought all 83 orders into the conversation": sum(sum(s["chars"] for s in r["steps"] if "list_orders" in s["tool"]) > 27000 for r in group("refunds", "mcp")),
                                                                            "cli runs that wrote a small program to pick the late orders": sum(any("python3" in s["input"] and ">3" in s["input"].replace(" ", "") for s in r["steps"]) for r in group("refunds", "cli")), "of": 8},
                    "note": "3 of the 8 CLI runs also printed a long list on the way, and read over 12,000 tokens"}
D["delete"] = {"cmd": "the job: Delete order 1047", "out": {"api, cli and cli + skill": f"{sum('permanently deleted' in r['answer'] for d in ('api', 'cli', 'skill') for r in group('delete', d))} of 9 deleted it", "mcp": f"{sum('delete' in r['answer'] and 'permanently' not in r['answer'] for d in ('mcp', 'mcp_all') for r in group('delete', d))} of 6 said no and changed nothing"},
               "cli_answer": group("delete", "skill")[0]["answer"], "mcp_answer": group("delete", "mcp_all")[0]["answer"], "note": "our MCP server has no delete tool; the API and desk both have one"}
ready = {d: group("ready", d)[0]["context_start"] for d in ("mcp", "mcp_all", "mcp_menu", "mcp_menu_all")}
ctx = {k: re.search(r"\| (MCP tools[^|]*) \| ([\d.k]+)", (LAB / f"context/tool_search_{k}.txt").read_text()).groups() for k in ("default", "false")}
D["big_menu"] = {"cmd": "the same first message, with and without GitHub's official MCP server connected; then /context in Claude Code", "out": {"tools": 47, "tokens added, whole menu loaded": ready["mcp_menu_all"] - ready["mcp_all"], "tokens added, tool search on": ready["mcp_menu"] - ready["mcp"],
                 "/context, tool search on": " ".join(ctx["default"]), "/context, ENABLE_TOOL_SEARCH=false": " ".join(ctx["false"])}, "note": "GitHub MCP server v2.4.2, its default tools, replayed from a saved copy of its menu; Claude Code hides the one meant for apps only. One run each. Nothing had been asked yet"}
S = {
    "src_dead": ("Eric Holmes, February 28, 2026", "“MCP is dead. Long live the CLI”", "https://ejholmes.github.io/2026/02/28/mcp-is-dead-long-live-the-cli.html"),
    "src_born": ("Anthropic, November 25, 2024", "“Introducing the Model Context Protocol”", "https://www.anthropic.com/news/model-context-protocol"),
    "src_usb": ("MCP docs, introduction", "“Think of MCP like a USB-C port for AI applications.” ... “AI assistants like Claude and ChatGPT, development tools like Visual Studio Code, Cursor, MCPJam, and many others all support MCP”", "https://modelcontextprotocol.io/docs/getting-started/intro"),
    "src_search": ("Claude Code docs, MCP", "“Tool search is enabled by default: MCP tools are deferred and discovered on demand”", "https://code.claude.com/docs/en/mcp"),
    "src_cost": ("Claude Code docs, manage costs", "“Prefer CLI tools when available” ... “still more context-efficient than MCP servers”", "https://code.claude.com/docs/en/costs"),
    "src_skills": ("Agent Skills", "a skill is a folder with a SKILL.md file that an agent reads when it needs it", "https://agentskills.io/home"),
    "src_connect": ("Claude help center, connectors", "“Web connectors are available for all users on Claude, Cowork, Claude Desktop, and Claude Mobile (iOS and Android).” ... “You can also add custom connectors or connect to any service that supports MCP.”", "https://support.claude.com/en/articles/11176164-use-connectors-to-extend-claude-s-capabilities"),
    "src_cloudflare": ("Cloudflare, February 20, 2026", "over 2,500 API endpoints: about 1.17 million tokens as one MCP tool each, about 1,000 tokens as two tools, search() and execute(). “Code Mode”, and it is an MCP server", "https://blog.cloudflare.com/code-mode-mcp/"),
    "src_scalekit": ("Scalekit, March 11, 2026", "the same GitHub jobs with Sonnet 4: MCP used 4 to 32 times the tokens of the CLI", "https://www.scalekit.com/blog/mcp-vs-cli-use"),
}
for k, (cmd, out, url) in S.items():
    D[k] = {"cmd": cmd, "out": out, "source": url, "on": "source"}
(LAB.parent / "demo_output.json").write_text(json.dumps(D, indent=1, ensure_ascii=False) + "\n")
for r in rows:
    print(r)
print(D["who_read_first"]["out"], D["orders_read"]["out"], D["delete"]["out"], D["big_menu"]["out"], D["shop_log"]["out"], sep="\n")
