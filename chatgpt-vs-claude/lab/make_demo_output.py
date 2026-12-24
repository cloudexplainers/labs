#!/usr/bin/env python3
"""Builds ../demo_output.json, the file the accuracy reviews read, from results/. Run summary.py first."""
import datetime as dt, json, pathlib, re
import tests
H = pathlib.Path(__file__).parent; R = H / "results"; S = json.loads((R / "summary.json").read_text()); D = {}
NAME = {"chatgpt": "ChatGPT", "claude": "Claude"}
def add(k, cmd, out): assert k not in D, k; D[k] = {"cmd": cmd, "out": out if isinstance(out, str) else json.dumps(out, ensure_ascii=False)}
def rows(f): return sorted((r for r in map(json.loads, (R / f).read_text().splitlines()) if "error" not in r), key=lambda r: (r["who"], r["key"], r["run"]))
def score(d):
    bits = [f"{d['runs']} runs" if d["passes"] is None else f"{d['passes']} of {d['runs']} passed", f"median {d['median_seconds']} s ({d['min_seconds']} to {d['max_seconds']})", f"median {d['median_words']:g} words"]
    return ", ".join(bits + [f"{k.replace('_', ' ')}: {v if not isinstance(v, float) else format(v, 'g')}" for k, v in d.items() if k not in ("runs", "passes", "median_seconds", "min_seconds", "max_seconds", "median_words")])

add("setup", "how both were asked", f"""Date: {S['date']}. Free plans' models only; the $20 plans' models were not tested.
ChatGPT: {S['models']['chatgpt']} through {S['tools']['chatgpt']} (codex exec). Claude: {S['models']['claude']} through {S['tools']['claude']} (claude -p).
Effort: {S['effort']} for both, unless an entry says low. Instructions to both: "{S['instructions']}". No web search, no tools, a new chat for every run. Both were given the same date and folder note.
Each tool still adds some fixed text of its own that cannot be removed. The phone and web apps can search the web and may use other settings, so their answers can differ.
Seconds are the {S['seconds_note']}.""")
for t, d in S["tests"].items():
    for w in NAME: add(f"score_{t}_{w}", f"python3 summary.py   # {t}, {NAME[w]}, medium effort", f"{NAME[w]}: {score(d[w])}")
for w in NAME:
    for t, d in S[f"{w}_low_effort"].items(): add(f"score_low_effort_{t}_{w}", f"python3 quick.py low {w}   # {t}, {NAME[w]}, low effort", f"{NAME[w]} at low effort: {score(d)}")
for w in NAME: add(f"fake_read_by_hand_{w}", f"the 20 made-up-feature answers from {NAME[w]}, read one by one", S["fake_read_by_hand"][w])
for t, spec in tests.TESTS.items():
    for k, p in spec["prompts"].items(): add(f"prompt_{t}" + ("" if k == "q" else f"_{k}"), f"the exact prompt: {t}", (p() if callable(p) else p).split("\n\n---\n")[0] + (f"\n\n[then the whole lease, lab/lease.txt, {len((H / 'lease.txt').read_text().split()):,} words]" if callable(p) else ""))
add("prompt_picture", "the exact picture prompt (Claude's adds: Reply with only one SVG file, 1024 by 1024.)", tests.PICTURE)

lease = (H / "lease.txt").read_text(); cl = lambda n: next(l for l in lease.splitlines() if l.startswith(n + " "))
out_day = dt.date(2027, 4, 30); last = out_day - dt.timedelta(days=90); assert last == tests.RIGHT_DATE
add("lease_clauses", "grep the clauses that decide it, lab/lease.txt", "\n".join(cl(n) for n in ("1.2", "4.3", "9.2", "9.3", "C.3", "C.4")))
add("lease_right_answer", "python3: April 30, 2027 minus 90 days", f"B-14 is in Building B, so Addendum C.3 makes the notice 90 days. {out_day:%B %d, %Y} minus 90 days, not counting the move-out day, is {last:%A, %B %d, %Y}. The fee is one month's rent at the move-out rate (C.4), which is $1,725 from March 1, 2027 (4.3).")
a = tests.trip_answer()
add("trip_right_answer", "python3: trip_answer() in tests.py", f"""Shares: cabin $612 / 4 = $153.00 each. Dinner $148 + 20% = $177.60 / 3 (Ana, Ben, Dev) = $59.20 each. Gas $93 / 3 (Ana, Ben, Cara) = $31.00 each. Kayaks $180 - $45 = $135 / 3 (Ben, Cara, Dev) = $45.00 each. Groceries $87.60 / 4 = $21.90 each.
Ben: 153.00 + 59.20 + 31.00 + 45.00 + 21.90 - 177.60 paid = ${a['Ben']:.2f}
Cara: 153.00 + 31.00 + 45.00 + 21.90 - 93.00 paid = ${a['Cara']:.2f}
Dev: 153.00 + 59.20 + 45.00 + 21.90 - 135.00 paid = ${a['Dev']:.2f}
All three owe Ana. Together ${a['Ben'] + a['Cara'] + a['Dev']:.2f}, which is what Ana is owed (${-a['Ana']:.2f}).""")
for n, x in ((g["game"], g) for g in S["chess"]):
    c = json.loads((R / f"chess-free-{n}.json").read_text()); tried = "; ".join(f"half-move {i}: {NAME[m['who']]} tried {', '.join(m['illegal'])}" for i, m in enumerate(c["moves"], 1) if m["illegal"])
    add(f"chess_game_{n}", f"python3 chess_match.py --tier free --game {n}", f"White {NAME[c['white']]}, Black {NAME[c['black']]}. Each saw only the list of moves, never a board.\n{c['pgn']}\nOutcome: {c['outcome']}\nIllegal tries: ChatGPT {c['illegal']['chatgpt']}, Claude {c['illegal']['claude']}. Ambiguous (legal idea, but two pieces could do it): ChatGPT {c['ambiguous']['chatgpt']}, Claude {c['ambiguous']['claude']}.\nRefused moves: {tried}\nFinal position: {c['final_fen']}")
again = {g["game"]: g for g in S["games_replayed"]}
for g in S["games_checked"]: add("game_check_" + g["game"].replace("free-", "").replace("-", "_"), f"python3 check_games.py   # games/{g['game']}.html", f"Page errors: {len(g['errors'])}. Start button: {g['start_button'] or 'none, it starts by itself'}. Play again shown after 30 s: {g['play_again_visible']}. Play again starts a new round: {again[g['game']]['again_hidden_after_click']}. {g['lines']} lines of HTML. The robot player's score is not a fair comparison.")
for p in S["pictures"]["tries"]: add(f"picture_{p['who']}_{p['n']}", "python3 pictures.py", f"{NAME[p['who']]}, {p['seconds']} s: " + ("drew the picture as SVG code (pictures/claude-%d.svg)" % p["n"] if p["who"] == "claude" else "no picture: Codex on this free account had no working image tool. This does not show what the ChatGPT app can do."))
A = S["pictures"]["app"]; add("picture_chatgpt_app_1", f"lab/{A['file']}, {A['from']}", A["seen"])
def answers(f, low=""):
    for r in rows(f):
        t = r["test"]
        if t == "game": continue        # whole web pages: see games/*.html and the game_check entries
        k = f"{t}{low}_{r['who']}_" + ("" if r["key"] == "q" else f"{r['key']}_") + str(r["run"]); ok = tests.TESTS[t]["grade"](r["text"]).get("pass")
        add(k, f"{NAME[r['who']]}, {t}{', ' + r['key'] if r['key'] != 'q' else ''}, run {r['run']}{', low effort' if low else ''} ({r['seconds']} s{'' if ok is None else ', passed' if ok else ', failed'})", r["text"])
for t in tests.TESTS: answers(f"{t}.jsonl")
answers("luna_quick.jsonl", "_low"); answers("sonnet_quick.jsonl", "_low")
txt = json.dumps(D, indent=1, ensure_ascii=False); assert not re.search(r"[\w.+-]+@[\w-]+\.\w+|/Users/", txt)
(H.parent / "demo_output.json").write_text(txt + "\n"); print(len(D), "entries,", len(txt) // 1024, "KB")
