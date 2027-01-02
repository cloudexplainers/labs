#!/usr/bin/env python3
"""Files whatever is still in the Inbox by hand, the finished archive the opening searches. (Kept as a script so the lab can be rebuilt.)"""
import json
from api import call, docs, names
ans = {a["file"]: a for a in json.load(open("answers.json"))}; box = next(i for i, n in names("tags").items() if n == "Inbox")
def make(kind, name):
    return {v: k for k, v in names(kind).items()}.get(name) or call(f"{kind}/", {"name": name, "matching_algorithm": 6, "match": "", "is_insensitive": True})["id"]
for d in docs():
    if box in d["tags"]:
        a = ans[d["title"]]; call(f"documents/{d['id']}/", {"correspondent": make("correspondents", a["who"]), "document_type": make("document_types", a["what"]), "tags": [t for t in d["tags"] if t != box]}, "PATCH")
