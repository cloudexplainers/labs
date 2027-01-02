#!/usr/bin/env python3
"""After pile.py: the folder is empty, and how long the 53 papers took by Paperless-ngx's own task list."""
from datetime import datetime as D
from shell import Shell, save
from api import call, wait_docs
wait_docs(54); s = Shell(); s.run("cd ~/paperless-ngx"); T = []
p = 1
while True:
    r = call(f"tasks/?page_size=100&page={p}"); T += r if isinstance(r, list) else r["results"]
    if isinstance(r, list) or not r.get("next"): break
    p += 1
T = [t for t in T if t["task_name"] == "consume_file" and t["type"] != "manual_task"]; f = D.fromisoformat
secs = round((max(f(t["date_done"]) for t in T) - min(f(t["date_created"]) for t in T)).total_seconds())
save("eaten", "ls consume | wc -l", s.run("ls consume | wc -l"), secs=secs, papers=len(T), failed=sum(t["status"] != "SUCCESS" for t in T))
