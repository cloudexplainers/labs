#!/usr/bin/env python3
"""Bookkeeping for the Antigravity runs, which are driven by hand in the real app (its own agent, its own window).

  ag.py reset [rules]         put the project folder back to the starting commit (in place: the app keeps its project)
  ag.py wait                  block until the agent's first file change, print seconds since `start`
  ag.py start                 note the moment the prompt was sent
  ag.py save NAME 'PROMPT' MODEL MODE WORKED_S 'STEP; STEP; ...'   measure the repo and append the run to ag_runs.json
"""
import json
import subprocess
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parent
REPO = Path("/Users/Shared/agent-lab/antigravity/tip-split")
T0 = Path("/Users/Shared/agent-lab/antigravity/.t0")
OUT = LAB / "ag_runs.json"
sys.path.insert(0, str(LAB))
from run_claude import measure  # noqa: E402


def sh(*a, **k):
    return subprocess.run(a, capture_output=True, text=True, **k).stdout


def reset(rules="none"):
    """Rebuild the starting repo beside the project, then swap its contents in (same folder, same inode)."""
    tmp = REPO.parent / ".fresh"
    subprocess.run(["bash", str(LAB / "make_repo.sh"), str(tmp), rules], check=True)
    subprocess.run(f"find '{REPO}' -mindepth 1 -maxdepth 1 -exec rm -rf {{}} + && cp -R '{tmp}'/. '{REPO}'/ && rm -rf '{tmp}'",
                   shell=True, check=True)
    print(sh("git", "log", "--oneline", cwd=REPO).strip(), "|", sh("git", "status", "--short", cwd=REPO).strip() or "clean",
          "|", ", ".join(sorted(p.name for p in REPO.iterdir() if p.name != ".git")))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "reset":
        reset(sys.argv[2] if len(sys.argv) > 2 else "none")
    elif cmd == "start":
        T0.write_text(str(time.time()))
        print("t0", T0.read_text())
    elif cmd == "wait":
        t0 = float(T0.read_text())
        limit = float(sys.argv[2]) if len(sys.argv) > 2 else 240
        while time.time() - t0 < limit:
            s = sh("git", "status", "--short", cwd=REPO).strip()
            if s:
                print(f"first change at {time.time() - t0:.1f} s: {s!r}")
                break
            time.sleep(0.5)
        else:
            print(f"no change after {limit} s")
    elif cmd == "save":
        name, prompt, model, mode, worked, steps = sys.argv[2:8]
        runs = json.loads(OUT.read_text()) if OUT.exists() else []
        runs = [r for r in runs if r["name"] != name]
        run = {"tool": "Antigravity", "name": name, "prompt": prompt, "model": model, "mode": mode,
               "version": sh("defaults", "read", "/Applications/Antigravity.app/Contents/Info", "CFBundleShortVersionString").strip(),
               "worked_s": float(worked), "steps": [s.strip() for s in steps.split(";") if s.strip()],
               "note": sys.argv[8] if len(sys.argv) > 8 else "", **measure(REPO)}
        runs.append(run)
        OUT.write_text(json.dumps(runs, indent=1) + "\n")
        print(name, run["tests"], run["stat"].splitlines()[-1] if run["stat"] else "no diff", len(run["steps"]), "steps")
