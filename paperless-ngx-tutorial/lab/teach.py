#!/usr/bin/env python3
"""The learning test: file some papers by hand, let Paperless-ngx learn from them, then see where it files papers it has never seen.
Usage: teach.py <answers.json> <how many to file by hand> [inbox]   (the rest are asked for suggestions; nothing is changed on them)"""
import json, subprocess, sys
from api import call, docs, names
ans = {a["file"]: a for a in json.load(open(sys.argv[1]))}; n = int(sys.argv[2])
ds = sorted(docs(), key=lambda d: d["title"]); first, rest = ds[:n], ds[n:]
def make(kind, name, **kw):
    have = {v: k for k, v in names(kind).items()}
    return have.get(name) or call(f"{kind}/", {"name": name, "matching_algorithm": 6, "match": "", "is_insensitive": True, **kw})["id"]
for d in first:
    a = ans[d["title"]]; call(f"documents/{d['id']}/", {"correspondent": make("correspondents", a["who"]), "document_type": make("document_types", a["what"])}, "PATCH")
box = [call("tags/", {"name": "Inbox", "is_inbox_tag": True, "matching_algorithm": 0})["id"]] if "inbox" in sys.argv and "Inbox" not in names("tags").values() else [k for k, v in names("tags").items() if v == "Inbox"] if "inbox" in sys.argv else []
for d in first: call(f"documents/{d['id']}/", {"tags": []}, "PATCH")
for d in rest: call(f"documents/{d['id']}/", {"correspondent": None, "document_type": None, "tags": box}, "PATCH")       # "inbox": not checked yet, so it must not learn from them
print(subprocess.run("docker exec -u paperless paperless-webserver-1 python3 /usr/src/paperless/src/manage.py document_create_classifier", shell=True, capture_output=True, text=True).stderr[-300:])
who, what = names("correspondents"), names("document_types"); rows = []
for d in rest:
    s = call(f"documents/{d['id']}/suggestions/"); a = ans[d["title"]]
    rows.append({"paper": d["title"], "who": a["who"], "said": [who[i] for i in s["correspondents"]], "what": a["what"], "said_what": [what[i] for i in s["document_types"]], "seen": sum(ans[x["title"]]["who"] == a["who"] for x in first)})
ok = [r for r in rows if r["said"] == [r["who"]]]
score = {"filed_by_hand": len(first), "asked": len(rows), "sender_right": len(ok), "sender_wrong": sum(bool(r["said"]) and r not in ok for r in rows), "sender_blank": sum(not r["said"] for r in rows), "type_right": sum(r["said_what"] == [r["what"]] for r in rows)}
table = "\n".join(f'{"right" if r in ok else "blank" if not r["said"] else "wrong"} {r["paper"]}: {r["who"]} -> {r["said"] or "nothing"} (sender seen {r["seen"]} times before); type {r["what"]} -> {r["said_what"] or "nothing"}' for r in rows)
from shell import save
save("learn_inbox" if "inbox" in sys.argv else "learn_plain", "lab/teach.py answers.json 30" + (" inbox" if "inbox" in sys.argv else ""), json.dumps(score) + "\n" + table, **score)
