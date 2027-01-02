#!/usr/bin/env python3
"""Rules only look at new papers. This is the command that applies them to the ones already there.  retag.py <key>"""
import sys
from shell import Shell, save
from api import docs, names
s = Shell(); s.run("cd ~/paperless-ngx"); k = sys.argv[1]; c = "docker compose exec webserver document_retagger --tags --overwrite" if k == "car_right" else "docker compose exec webserver document_retagger --tags"
o = s.run(c); i = next(i for i, n in names("tags").items() if n == "Car"); w = names("correspondents"); D = docs(tags__id__all=i)
save(k, c, o, secs=round(s.secs, 1), tagged=sorted(d["title"] + ": " + (w.get(d["correspondent"]) or "sender blank") for d in D), inbox_left=len(docs(tags__name__iexact="Inbox")))
print(D and [d["title"] for d in D], len(docs(tags__name__iexact="Inbox")))
