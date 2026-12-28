#!/usr/bin/env python3
"""lab/tui_full.json (30 rows, as filmed) -> tui.json: only the screens the video shows, each cut to 21 rows in a row so the words are big enough on a phone. No row is changed or moved."""
import json
from pathlib import Path
L = Path(__file__).resolve().parent
D = json.loads((L / "tui_full.json").read_text())
ROWS, TOP = 21, {"ask_launch": 9, "ask_typed": 9, "ask_permission": 8, "answer": 0, "refund_back_3": 1, "refund_back_2": 1}
D["screens"] = [{**s, "rows": s["rows"][TOP[s["name"]]:TOP[s["name"]] + ROWS], "text": "\n".join(s["text"].split("\n")[TOP[s["name"]]:TOP[s["name"]] + ROWS]), **({"cursor": None} if "cursor" in s else {})} for s in D["screens"] if s["name"] in TOP]
D["rows"] = ROWS
(L.parent / "tui.json").write_text(json.dumps(D, ensure_ascii=False) + "\n")
print([s["name"] for s in D["screens"]])
