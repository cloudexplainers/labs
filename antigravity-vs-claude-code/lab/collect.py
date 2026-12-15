#!/usr/bin/env python3
"""Builds ../demo_output.json from the lab's real runs: nothing in it is typed by hand.

  runs/claude-*.summary.json   every Claude Code run (run_claude.py), its tool calls, answer, diff and test result
  runs/claude-probe.jsonl      Claude Code's answers to the no-tools rules question (probe_claude.py)
  ag_runs.json, ag_probes.json every Antigravity run, driven in the real app; times and step lists are the app's own
                               ("Worked for 25s", "Ran run test suite"), the diff and test result are read from the repo
  ../docs_text.json            the official pages (fetch_docs.py); every quoted line is checked to be in them
plus the shell commands the video shows, run here in a fresh copy of the lab app."""
import json
import re
import statistics
import subprocess
from pathlib import Path

LAB = Path(__file__).resolve().parent
VID = LAB.parent
SHOW = Path("/Users/Shared/agent-lab/show/tip-split")
HOME = str(Path.home())
USER = Path.home().name


def clean(s):
    """No personal path or login name in anything the video or the labs repo shows (ls -l prints the owner)."""
    if not isinstance(s, str):
        return s
    return re.sub(rf"\b{re.escape(USER)}\b", "dev", s.replace(HOME, "~"))


def sh(cmd, cwd=SHOW):
    p = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    return clean((p.stdout + p.stderr).rstrip("\n"))


def step(sid, cmd, cwd=SHOW, shown=None):
    return {"id": sid, "cmd": shown or cmd, "out": sh(cmd, cwd)}


def slim(run):
    """A run as the video needs it: no raw diff noise beyond the patch itself, no personal paths."""
    r = json.loads(clean(json.dumps(run)))
    add = rem = 0
    for ln in (r.get("numstat") or "").splitlines():
        a, b, _ = ln.split("\t")
        add, rem = add + int(a), rem + int(b)
    r["added"], r["removed"] = add, rem
    r["files"] = [ln.split("\t")[2] for ln in (r.get("numstat") or "").splitlines()]
    r["passed"] = r["tests"].get("fail") == 0 and r["tests"].get("pass") == r["tests"].get("tests")
    return r


subprocess.run(["bash", str(LAB / "make_repo.sh"), str(SHOW)], check=True)
out = {
    "versions": {
        "claude_code": sh("claude --version", cwd=LAB),
        "antigravity": sh("defaults read /Applications/Antigravity.app/Contents/Info CFBundleShortVersionString", cwd=LAB),
        "node": sh("node --version", cwd=LAB),
    },
    "prompts": {},
    "steps": [
        step("ls", "ls"),
        step("split_js", "cat split.js"),
        step("node_split", "node -e 'console.log(require(\"./split.js\").splitBill(100, 0, 3))'"),
        step("npm_test", "npm test 2>&1 | grep -E '^(✔|✖|ℹ (tests|pass|fail))' ",
             shown="npm test"),
        step("npm_test_full", "npm test"),
        step("test_file", "cat test/split.test.js"),
        step("git_log", "git log --oneline"),
        step("claude_help_modes", "claude --help | grep -A3 -- '--permission-mode'", cwd=LAB),
        step("claude_help_chrome", "claude --help | grep -- '--chrome'", cwd=LAB),
    ],
}

# The fix Antigravity wrote in run neon-fix-2 (the run the video shows), applied to a fresh copy and run again here
FIXED = Path("/Users/Shared/agent-lab/show-fixed/tip-split")
subprocess.run(["bash", str(LAB / "make_repo.sh"), str(FIXED)], check=True)
_ag = {r["name"]: r for r in json.loads((LAB / "ag_runs.json").read_text())}
subprocess.run(["git", "apply", "-"], input=_ag["neon-fix-2"]["diff"] + "\n", text=True, cwd=FIXED, check=True)
out["steps"] += [
    step("fixed_diff", "git diff split.js", cwd=FIXED),
    step("fixed_node", "node -e 'console.log(require(\"./split.js\").splitBill(100, 0, 3))'", cwd=FIXED),
    step("fixed_test", "npm test 2>&1 | grep -E '^ℹ (tests|pass|fail)'", cwd=FIXED, shown="npm test"),
]
# The rules-file variants of the same repo
for variant, files in (("claude", ["CLAUDE.md"]), ("agents", ["AGENTS.md"]), ("import", ["CLAUDE.md", "AGENTS.md"]),
                       ("split", ["CLAUDE.md", "AGENTS.md"])):
    d = Path(f"/Users/Shared/agent-lab/show-{variant}/tip-split")
    subprocess.run(["bash", str(LAB / "make_repo.sh"), str(d), variant], check=True)
    out["steps"].append(step(f"rules_{variant}_ls", "ls", cwd=d))
    for f in files:
        out["steps"].append(step(f"rules_{variant}_{f.split('.')[0].lower()}", f"cat {f}", cwd=d))
out["steps"].append(step("changelog", "cat CHANGELOG.md", cwd=Path("/Users/Shared/agent-lab/show-agents/tip-split")))

# Claude Code runs
cc = {}
for f in sorted((LAB / "runs").glob("claude-*.summary.json")):
    r = slim(json.loads(f.read_text()))
    r.pop("numstat", None)
    cc[r["name"]] = r
    out["prompts"].setdefault(r["name"].rsplit("-", 1)[0].split("-")[0], r["prompt"])
out["claude_code"] = cc
out["claude_probe"] = [json.loads(ln) for ln in (LAB / "runs/claude-probe.jsonl").read_text().splitlines() if ln.strip()]

# Antigravity runs
ag = {}
for r in json.loads((LAB / "ag_runs.json").read_text()):
    r = slim(r)
    r.pop("numstat", None)
    ag[r["name"]] = r
out["antigravity"] = ag
out["antigravity_probe"] = json.loads((LAB / "ag_probes.json").read_text())


def group(runs, key, n_steps):
    rs = [r for r in runs if key(r)]
    times = [r.get("duration_s") or r.get("worked_s") for r in rs]
    return {"n": len(rs), "passed": sum(r["passed"] for r in rs), "seconds": times,
            "median_s": statistics.median(times) if times else None,
            "steps": [n_steps(r) for r in rs], "changed": [f"+{r['added']} -{r['removed']}" for r in rs]}


out["fix_table"] = {
    "Claude Code · Claude Opus 5.5": group(cc.values(), lambda r: r["name"].startswith("fix-"), lambda r: len(r["calls"])),
    "Antigravity · Gemini 4 Neon (Medium)": group(ag.values(), lambda r: r["name"].startswith("neon-fix-"), lambda r: len(r["steps"])),
    "Antigravity · Gemini 4 Neon (High)": group(ag.values(), lambda r: re.fullmatch(r"fix-\d", r["name"]), lambda r: len(r["steps"])),
    "Antigravity · Claude Opus 5.5 (Medium)": group(ag.values(), lambda r: r["name"].startswith("opus-fix-"), lambda r: len(r["steps"])),
    "Antigravity · Gemini 4 Hydrogen": group(ag.values(), lambda r: r["name"].startswith("hydrogen-fix-"), lambda r: len(r["steps"])),
}

# Official pages: each quote must be in the fetched text
docs = json.loads((VID / "docs_text.json").read_text())
QUOTES = {
    "ag_pricing": ["$0/month", "Experience Antigravity without a subscription plan", "Gemini 4 Hydrogen",
                   "Baseline agent quota refreshed weekly", "Google AI Pro", "Claude Opus 5.5 (thinking)"],
    "google_ai_plans": ["$19.99", "$99.99", "$199.99"],
    "ag_models": ["**Gemini 4 Hydrogen** is available on all plans and is the default model for Free",
                  "It’s the default model for new conversations if you haven’t chosen a model",
                  "`Low`, `Medium` (default), `High`, and `Extra`"],
    "ag_agent_settings": ["**Request Review** _(default)_", "Run commands in sandbox; ask before sensitive operations.",
                          "Automatically decide if commands run.", "Run all commands without restrictions."],
    "ag_rules": ["You can place an `AGENTS.md` or `GEMINI.md` file"],
    "ag_browser": ["No separate browser install or setup is required.",
                   "the main agent starts a `browser` subagent automatically in the built-in browser"],
    "ag_surfaces": ["a desktop app, a terminal, your code editor, or Python code"],
    "claude_pricing": ["$17", "$20", "Claude Code", "is included in all paid plans."],
    "cc_overview": ["Available in your terminal, IDE, desktop app, and browser."],
    "cc_memory": ["Reading `AGENTS.md` directly requires Claude Code v2.1.277 or later.",
                  "| An `AGENTS.md` and a `CLAUDE.md` or `CLAUDE.local.md` in your working directory or above it | Your `CLAUDE.md` files only |"],
    "cc_permission_modes": ["With Claude Code v2.1.283 or later, auto mode is the built-in starting permission mode for interactive terminal and VS Code sessions.",
                            "In Manual mode, Claude Code stops and asks you before most actions that edit files, run shell commands, or reach the network.",
                            "Only use this mode in isolated environments like containers, VMs, or dev containers without internet access, where Claude Code cannot damage your host system."],
}
out["docs"] = {}
for key, quotes in QUOTES.items():
    text = docs[key]["out"]
    for qt in quotes:
        assert qt in text, f"{key}: not in the fetched page: {qt!r}"
    out["docs"][key] = {"cmd": docs[key]["cmd"], "url": docs[key]["url"], "fetched": docs[key]["fetched"], "out": "\n".join(quotes)}

(VID / "demo_output.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
s = json.dumps(out)
assert HOME not in s and USER.lower() not in s.lower(), "a personal path or name is in the output"
print(json.dumps(out["versions"]))
for k, v in out["fix_table"].items():
    print(f"{k:42s} {v}")
print("steps:", [x["id"] for x in out["steps"]])
