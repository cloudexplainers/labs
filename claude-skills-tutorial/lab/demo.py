#!/usr/bin/env python3
"""The Claude Skills lab: every Claude Code run and shell command the video shows, written to demo_output.json.

Runs on the Mac in /Users/Shared/skills-lab (a neutral folder: no home folder, no personal files), with Claude Code
on the signed-in subscription (run.py strips every API key variable and stops if one is used). Each experiment gets
its own fresh copy of the small todo app repo (make_repo.sh), so no run sees another run's files."""
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

LAB = Path(__file__).resolve().parent
VID = LAB.parent
ROOT = Path("/Users/Shared/skills-lab")
sys.path.insert(0, str(LAB))
import run as runner  # noqa: E402

P_NOTES = "Write release notes for v1.1."
P_NATURAL = "What changed since the last version? Write it up for our users."
P_HI = "Say hi in three words."
ONLY = set(sys.argv[1:])            # optional: run only these experiment names


def fresh(name, skill=None, extra_skills=None, folder="release-notes"):
    """A fresh copy of the repo in ROOT/<name>/todo-api, with skill files copied in as {path: source}."""
    repo = ROOT / name / "todo-api"
    if repo.parent.exists():
        shutil.rmtree(repo.parent)
    repo.parent.mkdir(parents=True)
    subprocess.run(["bash", str(LAB / "make_repo.sh"), str(repo)], check=True)
    for dest, src in (skill or {}).items():
        d = repo / ".claude/skills" / folder / dest
        d.parent.mkdir(parents=True, exist_ok=True)
        d.write_text(src if isinstance(src, str) and "\n" in src else (LAB / "skill" / src).read_text())
    for name2, files in (extra_skills or {}).items():
        for dest, text in files.items():
            d = repo / ".claude/skills" / name2 / dest
            d.parent.mkdir(parents=True, exist_ok=True)
            d.write_text(text)
    return repo


def claude(tag, repo, prompt, extra=()):
    events = runner.run(tag, prompt, extra, cwd=str(repo))
    s = runner.summary(events, here=str(repo))
    s["errors"] = tool_errors(events)
    s["trace"] = trace(events, str(repo))
    s["requests"] = request_inputs(events)
    s["skill_text"] = skill_text(events)
    s["prompt"] = prompt
    s["headings"] = [ln.strip() for ln in s["text"].splitlines() if ln.lstrip().startswith("#")]
    return s


def tool_errors(events):
    out = []
    for ev in events:
        if ev.get("type") != "user":
            continue
        for c in ev["message"].get("content", []):
            if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("is_error"):
                b = c.get("content")
                b = b if isinstance(b, str) else " ".join(x.get("text", "") for x in b)
                out.append(b.strip())
    return out


def trace(events, here):
    """Each tool call in order with the first line of its real result: what Claude Code's screen shows."""
    here = here.rstrip("/") + "/"
    out, by_id = [], {}
    for ev in events:
        if ev.get("type") == "assistant":
            for c in ev["message"]["content"]:
                if c["type"] == "tool_use":
                    i = c["input"]
                    if c["name"] == "Skill":
                        arg = (i.get("skill") or "") + (" " + i["args"] if i.get("args") else "")
                    else:
                        arg = i.get("command") or i.get("file_path") or i.get("pattern") or ""
                    row = {"tool": c["name"], "head": f"{c['name']}({str(arg).replace(here, '')})"}
                    by_id[c["id"]] = row
                    out.append(row)
        elif ev.get("type") == "user":
            for c in ev["message"].get("content", []):
                if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("tool_use_id") in by_id:
                    b = c.get("content")
                    b = b if isinstance(b, str) else " ".join(x.get("text", "") for x in b if isinstance(x, dict))
                    body = [ln for ln in b.replace(here, "").splitlines() if ln.strip()]
                    by_id[c["tool_use_id"]].update({"err": bool(c.get("is_error")), "result": body[0] if body else "",
                                                    "more": max(0, len(body) - 1)})
    return out


def skill_text(events):
    for ev in events:
        if ev.get("type") != "user":
            continue
        for c in ev["message"].get("content", []):
            if isinstance(c, dict) and c.get("type") == "text" and c["text"].startswith("Base directory for this skill"):
                return re.sub(r"/Users/Shared/skills-lab/[^/]+/", "", c["text"])
    return None


def request_inputs(events):
    """Input tokens of every model request in the run (input + cache write + cache read), in order."""
    seen, out = set(), []
    for ev in events:
        if ev.get("type") != "assistant":
            continue
        m = ev["message"]
        if m.get("id") in seen:
            continue
        seen.add(m.get("id"))
        u = m.get("usage") or {}
        out.append(u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0))
    return out


def sh(repo, cmd):
    import os
    env = {**os.environ, "GIT_AUTHOR_NAME": "Dev", "GIT_AUTHOR_EMAIL": "dev@example.com", "GIT_COMMITTER_NAME": "Dev",
           "GIT_COMMITTER_EMAIL": "dev@example.com", "GIT_AUTHOR_DATE": "2026-12-01T09:00:00",
           "GIT_COMMITTER_DATE": "2026-12-01T09:00:00"}
    p = subprocess.run(["bash", "-c", cmd], cwd=repo, capture_output=True, text=True, env=env)
    return (p.stdout + p.stderr).rstrip()


def big_skill():
    """SKILL.md v1 plus a long 'examples' section: the same skill, about twenty times the size."""
    text = (LAB / "skill/SKILL.v1.md").read_text() + "\n## Examples of past release notes\n"
    for n in range(40, 0, -1):
        text += (f"\n### v0.{n}.0 (2025)\n### New\n- Add option {n} to the settings page.\n- Show a count of open todos on "
                 f"screen {n}.\n### Fixed\n- Fix the sort order of list {n} when two todos share a title.\n")
    return text


def shell_steps(keep=None, plain=True):
    """The commands the video types, run for real in a fresh copy of the repo, in order."""
    repo = fresh("shell")
    sk = ".claude/skills/release-notes"
    steps = []

    def step(sid, cmd, before=None):
        if before:
            before()
        steps.append({"id": sid, "cmd": cmd, "out": sh(repo, cmd)})

    def plain_claude(sid, cmd):
        """A plain `claude -p` in the repo, its printed answer captured as a viewer would see it (no API key)."""
        import os
        env = {k: v for k, v in os.environ.items() if k not in runner.STRIP}
        p = subprocess.run(["bash", "-c", cmd], cwd=repo, capture_output=True, text=True, env=env, timeout=600,
                           stdin=subprocess.DEVNULL)
        steps.append({"id": sid, "cmd": cmd, "out": p.stdout.rstrip()})   # what prints on screen; notices go to stderr

    if plain:
        plain_claude("plain_base", 'claude -p "Write release notes for v1.1." --setting-sources project')
    elif keep and "plain_base" in keep:            # a real Claude run: keep the captured one unless asked to redo it
        steps.append({"id": "plain_base", **keep["plain_base"]})
    step("log", "git log --oneline --decorate")
    step("mkdir", f"mkdir -p {sk}")
    step("ls_v1", f"ls {sk}",
         before=lambda: (repo / sk / "SKILL.md").write_text((LAB / "skill/SKILL.v1.md").read_text()))
    step("cat_v1", f"cat {sk}/SKILL.md")

    def finish():
        (repo / sk / "scripts").mkdir(exist_ok=True)
        (repo / sk / "references").mkdir(exist_ok=True)
        (repo / sk / "SKILL.md").write_text((LAB / "skill/SKILL.v3.md").read_text())
        (repo / sk / "scripts/collect.py").write_text((LAB / "skill/scripts/collect.py").read_text())
        (repo / sk / "references/style.md").write_text((LAB / "skill/references/style.md").read_text())
    step("tree", "find .claude -type f | sort", before=finish)
    step("cat_v3", f"cat {sk}/SKILL.md")
    step("cat_style", f"cat {sk}/references/style.md")
    step("collect", f"python3 {sk}/scripts/collect.py")
    step("collect2", f"python3 {sk}/scripts/collect.py")
    step("commit", 'git add .claude && git commit -q -m "Add release-notes skill" && git log --oneline -1 --stat')
    return steps


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    out_path = VID / "demo_output.json"
    out = json.loads(out_path.read_text()) if out_path.exists() and ONLY else {}
    out["claude_code"] = subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip()
    jobs = {}

    def want(name):
        return not ONLY or name in ONLY

    # A. no skill, the same request three times
    if want("base"):
        for i in (1, 2, 3):
            jobs[f"base{i}"] = (fresh(f"base{i}"), P_NOTES, ())
    # B. a first skill (SKILL.md only), the same request three times
    if want("skill1"):
        for i in (1, 2, 3):
            jobs[f"skill1_{i}"] = (fresh(f"skill1_{i}", {"SKILL.md": "SKILL.v1.md"}), P_NOTES, ())
    # C. the description decides: a vague one against the clear one, ten runs each, a request without the words
    if want("generic"):
        v1 = (LAB / "skill/SKILL.v1.md").read_text()
        lines = v1.split("\n")
        gen_vague = "\n".join([lines[0], "name: my-skill", "description: Helps with writing."] + lines[3:])
        gen_clear = "\n".join([lines[0], "name: my-skill"] + lines[2:])
        for i in range(1, 11):
            jobs[f"gvague{i}"] = (fresh(f"gvague{i}", {"SKILL.md": gen_vague}, folder="my-skill"), P_NATURAL, ())
            jobs[f"gclear{i}"] = (fresh(f"gclear{i}", {"SKILL.md": gen_clear}, folder="my-skill"), P_NATURAL, ())
    if want("bigused"):
        jobs["tok_big_used"] = (fresh("tok_big_used", {"SKILL.md": big_skill()}), P_NOTES, ())
    if want("desc"):
        vague = (LAB / "skill/SKILL.v1.md").read_text().replace(
            (LAB / "skill/SKILL.v1.md").read_text().split("\n")[2], "description: Helps with writing.")
        for i in range(1, 11):
            jobs[f"vague{i}"] = (fresh(f"vague{i}", {"SKILL.md": vague}), P_NATURAL, ())
            jobs[f"clear{i}"] = (fresh(f"clear{i}", {"SKILL.md": "SKILL.v1.md"}), P_NATURAL, ())
    # D. what a skill costs before it is used: no skill, a 17-line skill, the same skill at 20 times the size
    if want("tokens"):
        for i in (1, 2):
            jobs[f"tok_none{i}"] = (fresh(f"tok_none{i}"), P_HI, ())
            jobs[f"tok_small{i}"] = (fresh(f"tok_small{i}", {"SKILL.md": "SKILL.v1.md"}), P_HI, ())
            jobs[f"tok_big{i}"] = (fresh(f"tok_big{i}", {"SKILL.md": big_skill()}), P_HI, ())
    # E. the full skill: a script, a style guide, allowed-tools
    full = {"SKILL.md": "SKILL.v3.md", "scripts/collect.py": "scripts/collect.py",
            "references/style.md": "references/style.md"}
    approve = ("--allowedTools", "Skill(release-notes)")   # what saying yes to "Execute skill" does in a headless run
    if want("full"):
        jobs["full_ask"] = (fresh("full_ask", full), P_NOTES, ())
        for i in (1, 2, 3):
            jobs[f"full{i}"] = (fresh(f"full{i}", full), P_NOTES, approve)
        noallow = (LAB / "skill/SKILL.v3.md").read_text().replace("allowed-tools: Bash(python3 *)\n", "")
        jobs["noallow"] = (fresh("noallow", {**full, "SKILL.md": noallow}), P_NOTES, approve)
    # F. run it yourself with an argument; G. a skill only you can start
    if want("manual"):
        jobs["slash"] = (fresh("slash", full), "/release-notes v1.2", ())
        tag = {"tag-release": {"SKILL.md": (LAB / "skill/tag-release.md").read_text()}}
        jobs["tag_ask"] = (fresh("tag_ask", full, tag), "Tag this release as v1.1.", ())
        jobs["tag_slash"] = (fresh("tag_slash", full, tag), "/tag-release v1.1", ())

    if want("shell"):
        out["steps"] = shell_steps(keep=out, plain=want("plain") and bool(ONLY))
        for st in out["steps"]:          # each step also by its id, where the lint and the engine look commands up
            out[st["id"]] = {"cmd": st["cmd"], "out": st["out"]}
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {k: pool.submit(claude, k, *v) for k, v in jobs.items()}
        results = {k: f.result() for k, f in futs.items()}

    runs = out.setdefault("runs", {})
    for k, s in results.items():
        runs[k] = s
        print(f"{k}: skills={s['skills']} calls={len(s['calls'])} req={s['requests']} errors={len(s['errors'])}")
    if "tag_ask" in results or "tag_slash" in results:
        for k in ("tag_ask", "tag_slash"):
            runs[k]["git_tag_after"] = sh(ROOT / k / "todo-api", "git tag")
    out["model"] = next((s["model"] for s in runs.values() if s.get("model")), out.get("model"))
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
