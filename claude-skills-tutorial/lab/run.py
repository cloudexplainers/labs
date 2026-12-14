#!/usr/bin/env python3
"""One headless Claude Code request in the current folder, on the signed-in subscription (never an API key).

  python3 run.py NAME "request"      -> runs/NAME.jsonl (the raw stream) and prints the session the way
                                        Claude Code shows it: one line per tool call, then Claude's answer.

Only this project's settings load (--setting-sources project), no MCP servers, no session saved. The run stops
if Claude Code says it signed in with an API key instead of the subscription."""
import json
import os
import subprocess
import sys
from pathlib import Path

RUNS = Path(os.environ.get("SKILLS_LAB_RUNS", Path(__file__).resolve().parent / "runs"))
STRIP = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL", "CLAUDE_CODE_USE_BEDROCK",
         "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY", "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")


def run(name, prompt, extra=(), cwd=None):
    RUNS.mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k not in STRIP}
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", "--setting-sources", "project",
           "--strict-mcp-config", "--no-session-persistence", *extra]
    out = RUNS / f"{name}.jsonl"
    events = []
    with open(out, "w") as f:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, text=True, env=env, cwd=cwd)
        for raw in p.stdout:
            f.write(raw)
            try:
                ev = json.loads(raw)
            except ValueError:
                continue
            events.append(ev)
            if ev.get("type") == "system" and ev.get("subtype") == "init":
                if ev.get("apiKeySource") not in (None, "", "none"):
                    p.kill()
                    sys.exit(f"stopped: Claude Code would bill an API key ({ev.get('apiKeySource')})")
        p.wait()
    return events


def summary(events, here=None):
    """Tool calls, the skills Claude loaded, Claude's final answer and the first request's input tokens."""
    here = (here or os.getcwd()).rstrip("/") + "/"
    calls, skills, text, first_in, model, listed = [], [], "", None, None, []
    for ev in events:
        t = ev.get("type")
        if t == "system" and ev.get("subtype") == "init":
            model = ev.get("model")
            listed = ev.get("skills") or []
        if t == "assistant":
            u = ev["message"].get("usage") or {}
            if first_in is None and u:
                first_in = u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + \
                    u.get("cache_read_input_tokens", 0)
            for c in ev["message"]["content"]:
                if c["type"] == "tool_use":
                    i = c["input"]
                    if c["name"] == "Skill":
                        skills.append(i.get("skill") or i.get("command") or json.dumps(i))
                        arg = i.get("skill") or ""
                        if i.get("args"):
                            arg += " " + i["args"]
                    else:
                        arg = i.get("command") or i.get("file_path") or i.get("pattern") or i.get("path") or ""
                    calls.append(f"{c['name']}({str(arg).replace(here, '')})")
        if t == "result":
            text = ev.get("result") or ""
    return {"model": model, "calls": calls, "skills": skills, "text": text.strip(), "first_input_tokens": first_in,
            "listed_skills": listed}


if __name__ == "__main__":
    s = summary(run(sys.argv[1], sys.argv[2], sys.argv[3:]))
    for c in s["calls"]:
        print("⏺ " + c)
    print("⏺ " + s["text"])
