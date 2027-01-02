#!/bin/sh
# The learning test twice on the same papers: first with nothing marking the unfiled ones, then with an Inbox tag on them.
python3 - <<'P'
from api import call, names
for i in names("tags"): call(f"tags/{i}/", method="DELETE")
P
python3 teach.py answers.json 30
python3 - <<'P'
from api import call
call("tags/", {"name": "Inbox", "is_inbox_tag": True, "matching_algorithm": 6, "color": "#da6bcf"})
P
python3 teach.py answers.json 30 inbox
