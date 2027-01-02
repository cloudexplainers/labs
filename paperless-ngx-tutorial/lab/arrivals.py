#!/usr/bin/env python3
"""What the two later papers were filed as, by themselves."""
from api import docs, names
from shell import save
w, k, t = names("correspondents"), names("document_types"), names("tags")
for d in docs():
    if not d["title"].startswith("scan"): save("came_" + d["title"].split("-")[0], f"lab: {d['title']} after it arrived, nobody touched it", f"date {d['created']}; sender {w.get(d['correspondent'], 'blank')}; type {k.get(d['document_type'], 'blank')}; tags {[t[i] for i in d['tags']]}\n{d['content']}")
