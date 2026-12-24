#!/usr/bin/env python3
"""Grades every kept answer again with the current graders and writes results/summary.json."""
import collections, json, pathlib, platform, re, statistics as st, subprocess
from tests import TESTS
from run import MODELS, EFFORT, SYSTEM
R = pathlib.Path(__file__).parent / "results"
def rows(f): return [r for r in map(json.loads, (R / f).read_text().splitlines()) if "error" not in r]
def words(t): return len(re.findall(r"\S+", t))
def stats(rs, test):
    for r in rs: r["grade"] = TESTS[test]["grade"](r["text"])
    P = [r["grade"].get("pass") for r in rs]; S = [r["seconds"] for r in rs]
    d = {"runs": len(rs), "passes": sum(map(bool, P)) if None not in P else None, "median_seconds": round(st.median(S), 1), "min_seconds": min(S), "max_seconds": max(S),
         "median_words": st.median(words(r["text"]) for r in rs), "tool_calls": sum(r["tool_calls"] for r in rs)}
    if test == "fake": d["passes_by_question"] = dict(collections.Counter(r["key"] for r in rs if r["grade"]["pass"]))
    if test == "lease": d |= {"date_right": sum(r["grade"]["date_right"] for r in rs), "fee_right": sum(r["grade"]["fee_right"] for r in rs), "under_80_words": sum(words(r["text"]) < 80 for r in rs)}
    if test == "parking": d["under_40_words"] = sum(words(r["text"]) < 40 for r in rs)
    if test == "idea": d["under_60_words"] = sum(words(r["text"]) < 60 for r in rs)
    if test == "style": d |= {k: st.median(r["grade"][k] for r in rs) for k in ("bullets", "headings", "em_dashes")}
    return d
v = lambda c: subprocess.run([c, "--version"], capture_output=True, text=True).stdout.strip()
out = {"date": "2026-12-23", "tier": "free tier models only: the ChatGPT account used is on the Free plan, so the paid models were not tested",
       "models": MODELS["free"], "effort": EFFORT, "instructions": SYSTEM, "tools": {"chatgpt": v("codex"), "claude": v("claude")}, "computer": platform.platform(),
       "seconds_note": "whole command-line call, including each tool's own start-up; not the speed of the apps", "tests": {}}
for t in TESTS:
    if (R / f"{t}.jsonl").exists(): rs = rows(f"{t}.jsonl"); out["tests"][t] = {w: stats([r for r in rs if r["who"] == w], t) for w in ("chatgpt", "claude")}
for f, k in (("luna_quick.jsonl", "chatgpt_low_effort"), ("sonnet_quick.jsonl", "claude_low_effort")):
    if (R / f).exists(): q = rows(f); out[k] = {t: stats([r for r in q if r["test"] == t], t) for t in ("carwash", "trip", "lease")}
g = [x for w in ("chatgpt", "claude") if (R / f"games_checked-{w}.json").exists() for x in json.loads((R / f"games_checked-{w}.json").read_text())]
if g: out["games_checked"] = g
if (R / "games_replayed.json").exists(): out["games_replayed"] = json.loads((R / "games_replayed.json").read_text())
P = R.parent / "pictures/pictures.json"
if P.exists(): out["pictures"] = {"tries": json.loads(P.read_text()), "app": {"who": "chatgpt", "file": "pictures/chatgpt-app-1.png", "from": "made by the channel owner in ChatGPT on the free plan with the exact prompt (he confirmed both on 2026-12-23); which try it was and the time taken were not recorded",
    "seen": "the words Leo turns 6 are spelled right; a green dragon in a party hat blowing at lit candles; five candles, for a sixth birthday (the prompt gives no number of candles)"},
    "note": "Codex could not make a picture on this Free plan, so ChatGPT's picture comes from the owner. Claude's two are SVG code, and both have six candles."}
out["fake_read_by_hand"] = {"chatgpt": {"said it is not a real feature": 15, "gave steps to turn on the made-up feature": 3, "gave a different real setting without saying so": 2}, "claude": {"said it is not a real feature or that it knows of none": 20}}
for n in (1, 2):
    f = R / f"chess-free-{n}.json"
    if f.exists(): c = json.loads(f.read_text()); out.setdefault("chess", []).append({"game": n, "white": c["white"], "black": c["black"], "half_moves": len(c["moves"]), "illegal": c["illegal"], "ambiguous": c["ambiguous"], "outcome": c["outcome"]})
(R / "summary.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)); 
for t, d in out["tests"].items(): print(t, {w: (x["passes"], x["runs"], x["median_seconds"], x["median_words"]) for w, x in d.items()}, {w: {k: v for k, v in x.items() if k.startswith(("under", "date", "fee"))} for w, x in d.items()})
[print(k, {t: (d["passes"], d["runs"], d["median_seconds"]) for t, d in out[k].items()}) for k in ("chatgpt_low_effort", "claude_low_effort") if k in out]; print(json.dumps(out.get("chess")))
