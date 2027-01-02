#!/usr/bin/env python3
"""Take every label off for a take that happens before filing is taught, then put them back.   unfile.py off | on"""
import json, sys
from pathlib import Path
from api import call, docs
F = Path("/tmp/filed.json"); LATE = ("repair", "december-bill")          # these two arrived later
if sys.argv[1] == "off":
    D = docs(); F.write_text(json.dumps([{k: d[k] for k in ("id", "title", "correspondent", "document_type", "tags", "archive_serial_number")} for d in D]))
    for d in D: call(f"documents/{d['id']}/", {"correspondent": None, "document_type": None, "tags": [], "archive_serial_number": None}, "PATCH")
    for d in D:
        if d["title"] in LATE: call(f"documents/{d['id']}/", method="DELETE")
else:
    L = json.loads(F.read_text()); call("trash/", {"action": "restore", "documents": [d["id"] for d in L if d["title"] in LATE]})
    for d in L: call(f"documents/{d['id']}/", {k: d[k] for k in ("correspondent", "document_type", "tags", "archive_serial_number")}, "PATCH")
print(len(docs()), "documents")
