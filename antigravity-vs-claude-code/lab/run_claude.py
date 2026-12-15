#!/usr/bin/env python3
"""One headless Claude Code run in a fresh copy of the lab repo, on the signed-in subscription (never an API key).

  python3 run_claude.py NAME PROMPT [rules] [--mode MODE]
      -> /Users/Shared/agent-lab/claude/NAME/tip-split (the repo it worked in)
      -> runs/claude-NAME.jsonl (the raw stream, git-ignored) and one JSON summary on stdout

Only the project's own settings load (--setting-sources project), no MCP servers, no saved session. The run stops if
Claude Code says it signed in with an API key instead of the subscription."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parent
ROOT = Path("/Users/Shared/agent-lab")
RUNS = LAB / "runs"
STRIP = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL", "CLAUDE_CODE_USE_BEDROCK",
         "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY", "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")


def measure(repo):
    """What the run left behind: the test result and the change, read from the repo itself."""
    t = subprocess.run(["npm", "test"], cwd=repo, capture_output=True, text=True)
    out = t.stdout + t.stderr
    counts = {k: int(v) for k, v in (ln[2:].split() for ln in out.splitlines()
                                     if ln.startswith("ℹ ") and ln[2:].split()[0] in ("tests", "pass", "fail"))}
    git = lambda *a: subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True).stdout.rstrip()
    subprocess.run(["git", "add", "-A", "-N"], cwd=repo)        # so new files show in the diff
    return {"tests": counts, "status": git("status", "--short"), "stat": git("diff", "--stat"),
            "diff": git("diff"), "numstat": git("diff", "--numstat")}


def run(name, prompt, rules="none", mode="auto", extra=()):
    repo = ROOT / "claude" / name / "tip-split"
    subprocess.run(["bash", str(LAB / "make_repo.sh"), str(repo), rules], check=True)
    RUNS.mkdir(exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k not in STRIP}
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", "--setting-sources", "project",
           "--strict-mcp-config", "--no-session-persistence", "--permission-mode", mode, *extra]
    events, t0 = [], time.time()
    with open(RUNS / f"claude-{name}.jsonl", "w") as f:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, text=True, env=env, cwd=repo)
        for raw in p.stdout:
            f.write(raw)
            try:
                ev = json.loads(raw)
            except ValueError:
                continue
            ev["_t"] = round(time.time() - t0, 2)
            events.append(ev)
            if ev.get("type") == "system" and ev.get("subtype") == "init":
                if ev.get("apiKeySource") not in (None, "", "none"):
                    p.kill()
                    sys.exit(f"stopped: Claude Code would bill an API key ({ev.get('apiKeySource')})")
        p.wait()
    wall = round(time.time() - t0, 1)
    here = str(repo) + "/"
    calls, text, init, result = [], "", {}, {}
    by_id = {}
    for ev in events:
        t = ev.get("type")
        if t == "system" and ev.get("subtype") == "init":
            init = ev
        if t == "assistant":
            for c in ev["message"]["content"]:
                if c["type"] == "tool_use":
                    i = c["input"]
                    arg = i.get("command") or i.get("file_path") or i.get("pattern") or i.get("path") or \
                        i.get("skill") or ""
                    call = {"tool": c["name"], "arg": str(arg).replace(here, ""), "t": ev["_t"]}
                    by_id[c["id"]] = call
                    calls.append(call)
        if t == "user":
            for c in ev["message"].get("content", []):
                if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("tool_use_id") in by_id:
                    b = c.get("content")
                    b = b if isinstance(b, str) else " ".join(x.get("text", "") for x in (b or []))
                    by_id[c["tool_use_id"]]["error" if c.get("is_error") else "result"] = b.strip()[:600]
        if t == "result":
            result = ev
            text = ev.get("result") or ""
    return {"tool": "Claude Code", "name": name, "prompt": prompt, "rules": rules, "mode": mode,
            "version": init.get("claude_code_version"), "model": init.get("model"),
            "permissionMode": init.get("permissionMode"), "wall_s": wall,
            "duration_s": round((result.get("duration_ms") or 0) / 1000, 1), "turns": result.get("num_turns"),
            "denials": [d.get("tool_name") for d in result.get("permission_denials") or []],
            "calls": calls, "text": text.strip(), **measure(repo)}


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    mode = next((sys.argv[i + 1] for i, x in enumerate(sys.argv) if x == "--mode"), "auto")
    a = [x for x in a if x != mode] if "--mode" in sys.argv else a
    print(json.dumps(run(a[0], a[1], a[2] if len(a) > 2 else "none", mode), indent=1))
