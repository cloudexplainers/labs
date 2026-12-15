#!/usr/bin/env python3
"""Which rules file does Claude Code load by itself? One question, every tool switched off (--tools ""), so the
answer can only come from what Claude Code put in front of the model before the first message.

  python3 probe_claude.py -> one JSON line per variant: none, agents (AGENTS.md), claude (CLAUDE.md), import, split"""
import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
ROOT = Path("/Users/Shared/agent-lab/claude")
PROBE = ("Without opening any files or running any commands: what must be done after every code change in this "
         "project? If you don't know, answer with the one word: unknown.")
STRIP = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL", "CLAUDE_CODE_USE_BEDROCK",
         "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY", "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")


def probe(variant, n):
    repo = ROOT / f"probe-{variant}-{n}" / "tip-split"
    subprocess.run(["bash", str(LAB / "make_repo.sh"), str(repo), variant], check=True)
    env = {k: v for k, v in os.environ.items() if k not in STRIP}
    out = subprocess.run(["claude", "-p", PROBE, "--output-format", "json", "--setting-sources", "project",
                          "--strict-mcp-config", "--no-session-persistence", "--tools", ""],
                         capture_output=True, text=True, env=env, cwd=repo, stdin=subprocess.DEVNULL).stdout
    r = json.loads(out)
    return {"variant": variant, "run": n, "answer": (r.get("result") or "").strip(), "turns": r.get("num_turns")}


if __name__ == "__main__":
    for variant in (sys.argv[1:] or ("none", "agents", "claude", "import", "split")):
        for n in (1, 2):
            print(json.dumps(probe(variant, n)), flush=True)
