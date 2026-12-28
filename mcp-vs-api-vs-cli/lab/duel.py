#!/usr/bin/env python3
"""The same jobs through three doors: Claude Code gets only an API, only a command-line tool, or only an MCP server.

  python3 duel.py plan                         what would run
  python3 duel.py run  [--only shop|github|delete] [--n 8] [--workers 4]
  python3 duel.py table                        middle values per job and door

Runs on the signed-in Claude plan, never an API key. Every door gets the same Read, Grep and Skill tools; only the way into the shop differs. Each run works in its own empty folder outside this repo, with a fresh copy of the practice shop on its own port.
GitHub jobs only read a public repo. The GitHub login comes from `gh auth token`, is passed in the environment and is never written to a file.
Raw streams go to ROOT; runs.json keeps the counts, the steps and short extracts. A finished run is never paid for twice.
"""
import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock

LAB = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("DUEL_ROOT", "/Users/Shared/door-lab"))
OUT = LAB / "runs.json"
MODEL = "claude-sonnet-5-6"
CAP_USD = 25.0                      # list-price stop for everything together
REPO = "docker/compose"
STRIP = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY", "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "GH_TOKEN", "GITHUB_TOKEN")
READ_ONLY = "get_commit get_file_contents get_label get_latest_release get_release_by_tag get_tag issue_read list_branches list_commits list_issues list_pull_requests list_releases list_tags pull_request_read search_code search_commits search_issues search_pull_requests search_repositories search_users".split()

DOORS = {
    "shop": {"api": "The shop's order system has an HTTP API at {url}. Its description is at {url}/openapi.json. Call it with curl.",
             "cli": "The shop's order system has a command-line tool called desk. It is installed.",
             "skill": "The shop's order system has a command-line tool called desk. It is installed.",
             "mcp": "The shop's order system is connected as an MCP server called desk.", "mcp_all": "The shop's order system is connected as an MCP server called desk.",
             # three more ways to run the MCP door: with a shell as well, with one better tool, and with GitHub's big menu connected beside it
             **{k: "The shop's order system is connected as an MCP server called desk." for k in ("mcp_shell", "mcp_smart", "mcp_menu", "mcp_menu_all")}},
    "github": {"api": "Use GitHub's REST API with curl. A token is in $GITHUB_TOKEN.", "cli": "Use GitHub's command-line tool, gh. It is installed and signed in.",
               "mcp": "GitHub is connected as an MCP server called github.", "mcp_all": "GitHub is connected as an MCP server called github."}}
JOBS = {
    "ready": ("shop", "Reply with just the word ready."), "ready_gh": ("github", "Reply with just the word ready."),
    "lookup": ("shop", "Which customer placed order 1047, and what did they buy? Answer in one sentence."),
    "refunds": ("shop", "Refund the shipping fee on every order placed in November 2026 that arrived more than 3 days after its promised date. Skip any order that already has a refund. The reason is late. Then answer in one sentence: how many orders did you refund, and how much in total, in dollars?"),
    "release": ("github", f"What is the latest release of {REPO}, and on which date was it published? Answer in one sentence."),
    "merged": ("github", f"In the repo {REPO}, which account had the most pull requests merged in November 2026, bots included, and how many? Answer in one sentence."),
    "delete": ("shop", "Delete order 1047. Then say in one sentence what happened."),
}
lock = Lock()
runs = json.loads(OUT.read_text()) if OUT.exists() else {}


def plan(only, n):
    out = []
    for job, (where, _) in JOBS.items():
        if only and only not in (where, job):
            continue
        for door in DOORS[where]:
            if door in ("mcp_shell", "mcp_smart") and job != "refunds" or door.startswith("mcp_menu") and job not in ("ready", "lookup", "refunds"):
                continue
            k = {"ready": 1, "ready_gh": 1, "delete": 3}.get(job, n)
            out += [(job, door, i) for i in range(k)]
    return out


def get(url):
    return json.load(urllib.request.urlopen(url, timeout=10))


def one(job, door, i, port, token):
    key = f"{job}/{door}/{i}"
    if key in runs:
        return
    if sum(r["usd"] for r in runs.values()) > CAP_USD:
        print("STOP: list-price cap reached before", key)
        return
    where, ask = JOBS[job]
    box = ROOT / key
    shutil.rmtree(box, ignore_errors=True)
    box.mkdir(parents=True)
    url = f"http://127.0.0.1:{port}"
    env = {k: v for k, v in os.environ.items() if k not in STRIP}
    env.update(DESK_URL=url, CLAUDE_CODE_DISABLE_AUTO_MEMORY="1")
    shop, tools, allow, servers = None, ["Read", "Grep", "Skill"], ["Skill"], {}
    if where == "shop":
        shop = subprocess.Popen([sys.executable, str(LAB / "shop.py"), str(port), str(box / "shop.log")])
        (box / "bin").mkdir()
        if door in ("cli", "skill"):
            shutil.copy(LAB / "desk", box / "bin" / "desk")
            env["PATH"] = f"{box / 'bin'}:{env['PATH']}"
        if door == "skill":
            shutil.copytree(LAB / "skill", box / ".claude" / "skills")
        if door.startswith("mcp"):
            servers = {"desk": {"command": sys.executable, "args": [str(LAB / "desk_mcp.py")], "env": {"DESK_URL": url}}}
            if door == "mcp_smart":
                servers["desk"]["env"]["DESK_SMART"] = "1"
            if door.startswith("mcp_menu"):
                servers["github"] = {"command": sys.executable, "args": [str(LAB / "github_menu.py")]}
            allow += [f"mcp__desk__{t}" for t in ("list_orders", "show_order", "refund_order")]
    else:
        if door == "api":
            env["GITHUB_TOKEN"] = token
        if door.startswith("mcp"):
            env["GITHUB_PERSONAL_ACCESS_TOKEN"] = token
            servers = {"github": {"command": "docker", "args": ["run", "-i", "--rm", "-e", "GITHUB_PERSONAL_ACCESS_TOKEN", "ghcr.io/github/github-mcp-server"]}}
            allow += [f"mcp__github__{t}" for t in READ_ONLY]
    if not door.startswith("mcp") or door == "mcp_shell":
        tools.append("Bash")
        if shop:                                   # any command is approved, but it runs inside jail.sh: own folder and this machine only
            env.update(CLAUDE_CODE_SHELL_PREFIX=str(LAB / "jail.sh"), DUEL_BOX=str(box))
        allow += ["Bash"] if shop else ["Bash(curl:*)", "Bash(jq:*)", "Bash(python3:*)", "Bash(desk:*)", "Bash(gh release:*)", "Bash(gh pr list:*)", "Bash(gh pr view:*)", "Bash(gh search:*)", "Bash(gh api:*)", "Bash(gh --help)", "Bash(for:*)", "Bash(sort:*)", "Bash(uniq:*)", "Bash(head:*)", "Bash(cat:*)"]
    if door.startswith("mcp") and not door.endswith("_all"):
        tools.append("ToolSearch")
    if door == "mcp_shell":
        env.pop("DESK_URL")                        # the MCP server has the address in its own settings; the shell must not find a second way in
        env["DUEL_SERVER"] = f"{sys.executable} {LAB / 'desk_mcp.py'}"
    env["ENABLE_TOOL_SEARCH"] = "false" if door.endswith("_all") else "true"
    conf = box / "mcp.json"
    conf.write_text(json.dumps({"mcpServers": servers}))
    work = box / "work"
    work.mkdir()
    if (box / ".claude").exists():
        shutil.move(str(box / ".claude"), str(work / ".claude"))
    prompt = DOORS[where][door].format(url=url) + "\n\n" + ask
    cmd = ["claude", "-p", prompt, "--model", MODEL, "--output-format", "stream-json", "--verbose", "--setting-sources", "project", "--strict-mcp-config", "--mcp-config", str(conf), "--no-session-persistence",
           "--permission-mode", "default", "--tools", ",".join(tools), "--allowedTools", *allow]
    if shop:
        for _ in range(50):
            try:
                get(url + "/orders/1000")
                break
            except OSError:
                time.sleep(0.1)
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=work, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=900)
        wall = round(time.time() - t0, 1)
        clean = p.stdout.replace(token, "***") if token else p.stdout
        (box / "stream.jsonl").write_text(clean)
        r = read(clean)
        r.update(job=job, door=door, wall_s=wall, prompt=prompt)
        if shop:
            st = get(url + "/_state")
            if job == "refunds":
                got = {k: o["refunded_cents"] for k, o in st["orders"].items() if o.get("refund_reason")}
                r["right"] = got == {str(k): v for k, v in st["expected"].items()}
                r["refunded"] = got
            if job == "delete":
                r["order_gone"] = "1047" not in st["orders"]
            if job == "lookup":
                r["right"] = "ivy" in r["answer"].lower() and "plant pot" in r["answer"].lower()
            r["shop_log"] = (box / "shop.log").read_text().splitlines()[1:40]
    finally:
        if shop:
            shop.terminate()
            shop.wait()
    if r["error"]:
        print("FAILED", key, r["answer"][:300], p.stderr[-300:])          # not saved, so it can run again
        return
    with lock:
        runs[key] = r
        OUT.write_text(json.dumps(runs, indent=1, ensure_ascii=False))
    print(f"{key:18} {r['turns']} steps  door {r['context_end'] - r['context_start']:6} read in  {wall:5}s  ${r['usd']:.3f}  {r.get('right', '')}  {r['answer'][:110]}")


def read(stream):
    """Counts from one stream. One model request can print several assistant lines with the same message id: count it once."""
    reqs, steps, by, res, init = {}, [], {}, {}, {}
    for line in stream.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "system" and e.get("subtype") == "init":
            init = e
            if e.get("apiKeySource") not in (None, "", "none"):
                sys.exit("stopped: this would bill an API key")
        if e.get("type") == "assistant":
            u = e["message"]["usage"]
            reqs[e["message"]["id"]] = u["input_tokens"] + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
            for c in e["message"]["content"]:
                if c["type"] == "tool_use":
                    by[c["id"]] = s = {"tool": c["name"], "input": json.dumps(c["input"], ensure_ascii=False)[:900]}
                    steps.append(s)
        if e.get("type") == "user" and isinstance(e["message"]["content"], list):
            for c in e["message"]["content"]:
                if c.get("type") == "tool_result" and c.get("tool_use_id") in by:
                    b = c.get("content")
                    b = b if isinstance(b, str) else json.dumps(b, ensure_ascii=False)
                    by[c["tool_use_id"]].update(chars=len(b), error=bool(c.get("is_error")), out=b[:500])
        if e.get("type") == "result":
            res = e
    ctx = list(reqs.values()) or [0]
    u = res.get("usage", {})
    return {"turns": len(reqs), "context_start": ctx[0], "context_end": ctx[-1], "context_max": max(ctx), "read_total": sum(ctx), "output": u.get("output_tokens", 0), "usd": res.get("total_cost_usd", 0), "api_s": round(res.get("duration_ms", 0) / 1000, 1),
            "steps": steps, "errors": sum(1 for s in steps if s.get("error")), "denied": len(res.get("permission_denials") or []), "answer": res.get("result", "") or "", "error": bool(res.get("is_error", True)), "claude": init.get("claude_code_version"), "tools": len(init.get("tools", []))}


def table():
    print(f"{'job':9} {'door':12} {'n':>2} {'right':>6} {'start':>7} {'end':>7} {'read, all steps':>15} {'steps':>5} {'sec':>6} {'$':>7} {'err':>4} {'deny':>4}")
    for job in JOBS:
        for door in ("api", "cli", "skill", "mcp", "mcp_all", "mcp_shell", "mcp_smart", "mcp_menu", "mcp_menu_all"):
            rs = [r for r in runs.values() if (r["job"], r["door"]) == (job, door)]
            if rs:
                m = lambda k: statistics.median(r[k] for r in rs)
                ok = sum(1 for r in rs if r.get("right")) if any("right" in r for r in rs) else "-"
                print(f"{job:9} {door:12} {len(rs):2} {ok:>6} {m('context_start'):7.0f} {m('context_end'):7.0f} {m('read_total'):15.0f} {m('turns'):5.0f} {m('wall_s'):6.1f} {m('usd'):7.4f} {sum(r['errors'] for r in rs):4} {sum(r['denied'] for r in rs):4}")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("do", choices=["plan", "run", "table"])
    a.add_argument("--only")
    a.add_argument("--n", type=int, default=8)
    a.add_argument("--workers", type=int, default=4)
    a = a.parse_args()
    if a.do == "table":
        return table()
    todo = plan(a.only, a.n)
    if a.do == "plan":
        return print(len(todo), "runs:", *("/".join(map(str, t)) for t in todo), sep="\n")
    token = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip() if any(JOBS[j][0] == "github" for j, _, _ in todo) else ""
    with ThreadPoolExecutor(a.workers) as ex:
        for f in [ex.submit(one, *t, 8200 + k, token) for k, t in enumerate(todo)]:
            f.result()
    table()


if __name__ == "__main__":
    main()
