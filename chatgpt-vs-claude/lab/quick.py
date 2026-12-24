#!/usr/bin/env python3
"""Both free models again at low effort: how much did medium effort help each of them?
python3 quick.py low [chatgpt|claude]   -> results/luna_quick.jsonl or results/sonnet_quick.jsonl"""
import concurrent.futures as cf, json, pathlib, sys, tempfile, time
from run import ASK, MODELS, LOCK, OUT
from tests import TESTS
E = sys.argv[1]; RUNS = {"carwash": 10, "trip": 10, "lease": 5}; WHO = sys.argv[2] if len(sys.argv) > 2 else "chatgpt"; F = OUT / {"chatgpt": "luna_quick.jsonl", "claude": "sonnet_quick.jsonl"}[WHO]
have = {(r["test"], r["run"]) for r in map(json.loads, F.read_text().splitlines()) if "error" not in r} if F.exists() else set()
def one(j):
    t, n = j; p = TESTS[t]["prompts"]["q"]; p = p() if callable(p) else p
    row = {"test": t, "tier": "quick", "who": WHO, "model": MODELS["free"][WHO], "effort": E, "key": "q", "run": n, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    with tempfile.TemporaryDirectory(prefix="chat-") as d:
        t0 = time.time()
        try: row |= ASK[WHO](row["model"], p, d, E); row["seconds"] = round(time.time() - t0, 2); row["grade"] = TESTS[t]["grade"](row["text"])
        except Exception as e: row["error"] = str(e)[-600:]
    with LOCK, open(F, "a") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(t, n, row.get("seconds"), row.get("grade", {}).get("pass"), row.get("error", "")[:160], flush=True)
with cf.ThreadPoolExecutor(2) as ex: list(ex.map(one, [(t, n) for t, k in RUNS.items() for n in range(k) if (t, n) not in have]))
