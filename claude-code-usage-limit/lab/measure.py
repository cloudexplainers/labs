#!/usr/bin/env python3
"""What one small question costs in five different sessions, on the signed-in plan (never an API key).

  python3 measure.py warm      everything that needs no waiting (about 15 minutes)
  python3 measure.py short     the same question as the second message of a short chat
  python3 measure.py cold      run it 65 minutes or more after `warm`: the same question once the cache has expired
Results go to runs.json beside this file. Weights are Claude Code's own list-price figure (total_cost_usd), a yardstick:
Anthropic does not publish how plan limits are counted. A probe of the long session runs on a fork, so each starts the same.
"""
import json, os, pathlib, subprocess, sys, time

from autopsy import price

LAB = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path("/Users/Shared/limit-lab")
OUT = LAB / "runs.json"
ENV = {"HOME": os.environ["HOME"], "USER": os.environ["USER"], "LANG": "en_US.UTF-8", "TERM": "xterm-256color",
       "PATH": os.path.expanduser("~/.local/bin") + ":/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin",
       "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}
ASK = "In one short sentence, what does HTTP status 404 mean?"
OPUS, SONNET, HAIKU = "claude-opus-5-6", "claude-sonnet-5-6", "claude-haiku-5-5"
CAP = 12.0                                   # list-price dollars for all probes together: stop there
runs = json.loads(OUT.read_text()) if OUT.exists() else {}


def own_usd(r, model):
    """This probe's own list-price cost, from its own token counts (a resumed session's total may be a running one)."""
    p, t = price(model), r["ttl"] or {}
    w1 = t.get("ephemeral_1h_input_tokens", 0)
    return round((r["input"] * p[0] + (r["cache_write"] - w1) * p[1] + w1 * p[2] + r["cache_read"] * p[3] + r["output"] * p[4]) / 1e6, 4)


def spent():
    return sum(max(r["own_usd"], 0 if r["resumed"] else r["session_total_usd"]) for r in runs.values())


def claude(key, prompt, cwd, *extra, model=OPUS, stdin=None, mode="default"):
    if key in runs:                          # already measured: a rerun never pays twice
        return runs[key]
    if spent() > CAP:
        sys.exit(f"STOP before {key}: ${spent():.2f} spent, cap ${CAP}")
    cmd = ["claude", "-p", prompt, "--output-format", "json", "--setting-sources", "project", "--strict-mcp-config",
           "--permission-mode", mode, "--model", model, "--max-budget-usd", "4", *extra]
    t = time.time()
    p = subprocess.run(cmd, cwd=cwd, env=ENV, input=stdin, capture_output=True, text=True, timeout=1500)
    try:
        d = json.loads(p.stdout)
    except ValueError:
        sys.exit(f"{key}: no JSON\n{p.stdout[-600:]}\n{p.stderr[-600:]}")
    if isinstance(d, list):
        d = [e for e in d if e.get("type") == "result"][-1]
    if d.get("is_error"):
        sys.exit(f"{key}: {d.get('result')}")
    u = d["usage"]
    runs[key] = {"cmd": " ".join(c if " " not in c else f'"{c}"' for c in cmd[:3]) + f" --model {model}", "at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                 "seconds": round(time.time() - t, 1), "turns": d.get("num_turns"), "result": d.get("result", "")[:600], "session": d["session_id"],
                 "session_total_usd": d["total_cost_usd"], "input": u["input_tokens"], "cache_write": u["cache_creation_input_tokens"],
                 "cache_read": u["cache_read_input_tokens"], "output": u["output_tokens"], "ttl": u.get("cache_creation"),
                 "models": {m: v for m, v in d.get("modelUsage", {}).items()}, "subagents": (d.get("subagent_stats") or {}).get("spawned"),
                 "resumed": "--resume" in extra, "ended": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    runs[key]["own_usd"] = own_usd(runs[key], model)
    OUT.write_text(json.dumps(runs, indent=1))
    r = runs[key]
    print(f"{key:22} own ${r['own_usd']:.4f} total ${r['session_total_usd']:.4f}  in {r['input']} write {r['cache_write']} read {r['cache_read']} out {r['output']}  {r['seconds']}s  {r['result'][:70]!r}", flush=True)
    return r


def repo(name, extra=None):
    d = ROOT / name / "tip-split"
    subprocess.run(["bash", str(LAB / "make_repo.sh"), str(d), "none"], check=True)
    if extra:
        (d / "CLAUDE.md").write_text(extra)
    return d


def warm():
    d = repo("ask")
    claude("fresh_warmup", "Reply with OK.", d)             # so Claude Code's own instructions are cached for all of them
    claude("fresh_ask", ASK, d)
    subprocess.run([sys.executable, str(LAB / "logs.py"), str(ROOT / "logs")], check=True)
    logs = "\n".join(p.read_text() for p in sorted((ROOT / "logs").glob("*.log")))
    long = claude("long_fill", "These are the last four days of our shop's server log. Keep them in mind. Reply with OK.", d, stdin=logs)["session"]
    fork = lambda: ("--resume", long, "--fork-session")
    claude("long_ask", ASK, d, *fork())
    claude("long_ask_2", ASK, d, *fork())
    claude("long_ask_sonnet", ASK, d, *fork(), model=SONNET)  # the "cheaper" model, switched to in the middle
    c = claude("long_compact", "/compact", d, *fork())["session"]
    claude("compact_ask", ASK, d, "--resume", c)
    # the same bug fix on three models, three times each
    fix = "npm test fails. Find the bug, fix it in split.js and run npm test until all tests pass."
    for model, name in ((OPUS, "opus"), (SONNET, "sonnet"), (HAIKU, "haiku")):
        for n in (1, 2, 3):
            if "tests" in runs.get(f"fix_{name}_{n}", {}):
                continue
            d2 = repo(f"fix-{name}-{n}")
            claude(f"fix_{name}_{n}", fix, d2, "--allowedTools", "Bash(npm test:*)", "Edit", "Read", model=model, mode="acceptEdits")
            t = subprocess.run(["npm", "test"], cwd=d2, capture_output=True, text=True, env=ENV)
            runs[f"fix_{name}_{n}"]["tests"] = [l for l in (t.stdout + t.stderr).splitlines() if l.startswith(("ℹ pass", "ℹ fail"))]
            OUT.write_text(json.dumps(runs, indent=1))
    # one agent against a crowd of them, the same small review
    job = "Review split.js, page.js, index.html and style.css. Give one improvement for each file, one line each. Change nothing."
    claude("review_one", job + " Do it yourself, without subagents.", repo("review-one"), "--allowedTools", "Read")
    claude("review_crowd", job + " Use one subagent for each file, four in parallel.", repo("review-crowd"), "--allowedTools", "Read", "Agent", "Task")
    # a big instruction file is carried by every message
    rule = "- Keep functions small, name things for what they do, and explain any change to money rounding in the pull request.\n"
    for name, n in (("small", 20), ("big", 2000)):
        d3 = repo(f"rules-{name}", "# Project rules\n" + "".join(rule.replace("small", f"small ({i})", 1) for i in range(n)))
        claude(f"rules_{name}_first", "Reply with OK.", d3)
        claude(f"rules_{name}_ask", ASK, d3, "--resume", runs[f"rules_{name}_first"]["session"])
    OUT.write_text(json.dumps(runs, indent=1))
    print("DONE warm", time.strftime("%H:%M"))


def cold():
    claude("long_ask_cold", ASK, ROOT / "ask" / "tip-split", "--resume", runs["long_fill"]["session"], "--fork-session")
    claude("compact_ask_cold", ASK, ROOT / "ask" / "tip-split", "--resume", runs["compact_ask"]["session"], "--fork-session")
    ended = time.mktime(time.strptime(runs["short_ask_4"]["ended"][:19], "%Y-%m-%dT%H:%M:%S"))
    idle = (time.time() - ended) / 60
    if idle > 62:                            # the cache lives an hour: anything sooner would still be warm
        claude("short_ask_cold", ASK, ROOT / "ask" / "tip-split", "--resume", runs["fresh_ask"]["session"], "--fork-session")
    else:
        print(f"short_ask_cold skipped: last touched {idle:.1f} min ago")
    print("DONE cold")


def short():
    """The second message of a short chat, three times, each on its own fork: the partner of long_ask_2."""
    for n in (2, 3, 4):
        claude(f"short_ask_{n}", ASK, ROOT / "ask" / "tip-split", "--resume", runs["fresh_ask"]["session"], "--fork-session")
    print("DONE short")


{"warm": warm, "cold": cold, "short": short}[sys.argv[1]]()
