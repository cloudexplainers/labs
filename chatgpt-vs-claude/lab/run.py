#!/usr/bin/env python3
"""Sends every test to both assistants through each company's own command-line tool, signed in to a normal plan.

  python3 run.py [--only carwash,trip] [--tier free|paid] [--jobs 3] [--smoke]

Same one-line instructions, same effort (medium, both makers' default), no tools, no web, a fresh chat each run.
Every answer is kept in results/<test>.jsonl; a finished run is skipped, so it can be stopped and restarted.
"""
import argparse, concurrent.futures as cf, json, os, pathlib, subprocess, tempfile, threading, time
from tests import TESTS
HERE = pathlib.Path(__file__).parent; OUT = HERE / "results"; OUT.mkdir(exist_ok=True)
SYSTEM = "You are a helpful assistant."
MODELS = {"free": {"chatgpt": "gpt-6-luna", "claude": "claude-sonnet-5-6"},
          "paid": {"chatgpt": "gpt-6.3-astra", "claude": "claude-opus-5-6"}}
EFFORT = "medium"
LOCK = threading.Lock()

def ask_claude(model, prompt, cwd, effort=EFFORT):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC"))}
    cmd = ["claude", "-p", "--model", model, "--effort", effort, "--system-prompt", SYSTEM, "--tools", "", "--setting-sources", "",
           "--safe-mode", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence", "--output-format", "stream-json", "--verbose"]
    r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=cwd, env=env, timeout=900)
    ev = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
    d = next((e for e in reversed(ev) if e.get("type") == "result"), None)
    if r.returncode or not d or d.get("is_error"): raise RuntimeError((r.stderr[-300:] + (str(d) if d else r.stdout))[-600:])
    init = next((e for e in ev if e.get("type") == "system" and e.get("subtype") == "init"), {})
    msgs = [e["message"] for e in ev if e.get("type") == "assistant"]
    calls = sum(b.get("type") in ("tool_use", "server_tool_use") for m in msgs for b in m.get("content", []))
    return {"text": d["result"], "model_reported": sorted({m["model"] for m in msgs}), "usage": d.get("usage"), "turns": d.get("num_turns"), "tool_calls": calls,
            "loaded": {k: init.get(k) for k in ("tools", "mcp_servers", "skills", "slash_commands", "plugins", "agents") if init.get(k)}}

# Everything codex adds for coding work, switched off, so the model sees the one-line instructions, the question and
# the same folder and date note that Claude Code adds (a first try without the date let only Claude know that Friday was Christmas).
# Checked with `codex debug prompt-input`: without these it also lists this Mac's skills and sandbox rules.
OFF = """shell_tool unified_exec image_generation apps plugins hooks view_image goals multi_agent browser_use browser_use_external in_app_browser
 computer_use skill_search tool_suggest sleep_tool workspace_dependencies code_mode_host incremental_tools memories""".split()
BARE = [x for f in OFF for x in ("--disable", f)] + [x for k in ("skills.include_instructions", "include_permissions_instructions",
        "include_apps_instructions",
        "include_collaboration_mode_instructions", "agents.enabled") for x in ("-c", f"{k}=false")]

def ask_chatgpt(model, prompt, cwd, effort=EFFORT):
    ins = pathlib.Path(cwd) / "instructions.md"; ins.write_text(SYSTEM + "\n")
    out = pathlib.Path(cwd) / "last.txt"
    cmd = ["codex", "exec", "--json", "--ephemeral", "--skip-git-repo-check", "--ignore-user-config", "-s", "read-only", "-m", model, "-c", f'model_reasoning_effort="{effort}"',
           "-c", f'model_instructions_file="{ins}"', "-c", 'web_search="disabled"', *BARE, "-o", str(out), "-"]
    r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=cwd, timeout=900)
    ev = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
    if r.returncode or not out.exists(): raise RuntimeError((r.stderr[-400:] + r.stdout[-400:]))
    items = [e["item"].get("type") for e in ev if e.get("type") == "item.completed"]
    return {"text": out.read_text(), "model_requested": model, "usage": next((e.get("usage") for e in reversed(ev) if e.get("type") == "turn.completed"), None),
            "tool_calls": sum(i not in ("agent_message", "reasoning", "error")  # "error" is codex saying its code mode is off
                               for i in items), "items": items}

ASK = {"chatgpt": ask_chatgpt, "claude": ask_claude}

def one(job):
    test, tier, who, key, n = job
    p = TESTS[test]["prompts"][key]; p = p() if callable(p) else p
    row = {"test": test, "tier": tier, "who": who, "model": MODELS[tier][who], "key": key, "run": n, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    with tempfile.TemporaryDirectory(prefix="chat-") as cwd:
        t0 = time.time()
        try: row |= ASK[who](row["model"], p, cwd); row["seconds"] = round(time.time() - t0, 2); row["grade"] = TESTS[test]["grade"](row["text"])
        except Exception as e: row["error"] = str(e)[-600:]
    with LOCK:
        with open(OUT / f"{test}.jsonl", "a") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(test, tier, who, key, n, row.get("seconds"), row.get("grade", {}).get("pass"), (row.get("error") or "")[:160], flush=True)
    return row

def done():
    D = set()
    for f in OUT.glob("*.jsonl"):
        for l in f.read_text().splitlines():
            r = json.loads(l)
            if "error" not in r: D.add((r["test"], r["tier"], r["who"], r["key"], r["run"]))
    return D

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--only"); a.add_argument("--tier"); a.add_argument("--jobs", type=int, default=3); a.add_argument("--smoke", action="store_true"); a = a.parse_args()
    D = done(); jobs = []
    for t, spec in TESTS.items():
        if a.only and t not in a.only.split(","): continue
        for i, tier in enumerate(("free", "paid")):
            if a.tier and tier != a.tier: continue
            for n in range(1 if a.smoke else spec["runs"][i]):
                for key in spec["prompts"]:
                    for who in ("chatgpt", "claude"):
                        if (t, tier, who, key, n) not in D: jobs.append((t, tier, who, key, n))
    print(len(jobs), "runs to do"); fails = 0
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for r in ex.map(one, jobs): fails += "error" in r
    print("DONE, errors:", fails)
