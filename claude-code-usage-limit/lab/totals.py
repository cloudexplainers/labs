#!/usr/bin/env python3
"""Each probe's own cost, from runs.json: python3 totals.py

A resumed session's total_cost_usd is a running total, so a probe's own cost is the difference from the session it
continued. That is checked against the cost worked out from the probe's own token counts and autopsy.py's price table.
"""
import json, pathlib

runs = json.loads((pathlib.Path(__file__).resolve().parent / "runs.json").read_text())
BASE = {"compact_ask": "long_compact", "compact_ask_cold": "compact_ask", "short_ask_cold": "fresh_ask", "rules_small_ask": "rules_small_first", "rules_big_ask": "rules_big_first",
        **{f"short_ask_{n}": "fresh_ask" for n in (2, 3, 4)},
        **{k: "long_fill" for k in ("long_ask", "long_ask_2", "long_ask_sonnet", "long_compact", "long_ask_cold")}}
print(f"{'probe':18}{'written':>9}{'read':>9}{'out':>7}{'own $':>9}{'tokens $':>10}{'sec':>7}  answer")
total = 0
for k, r in runs.items():
    diff = r["session_total_usd"] - (runs[BASE[k]]["session_total_usd"] if k in BASE else 0)
    total += diff
    note = "" if abs(diff - r["own_usd"]) < 0.0006 else "  <- differs"
    print(f"{k:18}{r['cache_write']:>9}{r['cache_read']:>9}{r['output']:>7}{diff:>9.4f}{r['own_usd']:>10.4f}{r['seconds']:>7}  "
          f"{' '.join(r.get('tests', []))} {r['result'][:90]!r}{note}")
print(f"all probes ${total:.2f}")
