#!/usr/bin/env python3
"""Interleaved timings: the same job on macOS and on Linux (a container in Docker Desktop's VM, same chip).
Every round runs each job on both sides, swapping who goes first, and keeps every raw number.
Usage: bench.py ROUNDS OUT.json [test ...]"""
import json, os, re, subprocess, sys, time
from datetime import datetime, timezone
LAB = "/Users/Shared/ce-p249"
rounds, out, only = int(sys.argv[1]), sys.argv[2], sys.argv[3:]
def ms(pattern, text): return [float(x) for x in re.search(pattern, text).groups()]
T = {   # name: (Mac command, Linux command, pattern, what the numbers are)
 "hash":         ("node hash.js", "node hash.js", r"([\d.]+) ms", ["ms"]),
 "compute":      ("node calc.js", "node calc.js", r"in ([\d.]+) ms", ["ms"]),
 "start_noop":   ("./start 1000 ./noop", "./start 1000 ./noop", r"in ([\d.]+) ms", ["ms"]),
 "start_true":   ("./start 1000 /usr/bin/true", "./start 1000 /usr/bin/true", r"in ([\d.]+) ms", ["ms"]),
 "files":        ("cd mac.noindex && ../files 10000 t", "./files 10000 t", r"create ([\d.]+) ms, list ([\d.]+) ms, delete ([\d.]+) ms, total ([\d.]+)", ["create", "list", "delete", "total"]),
 "files_spotlight": ("./files 10000 t", None, r"create ([\d.]+) ms, list ([\d.]+) ms, delete ([\d.]+) ms, total ([\d.]+)", ["create", "list", "delete", "total"]),
}
def run(side, cmd):
    argv = ["/bin/bash", "-c", cmd] if side == "mac" else ["docker", "exec", "-w", "/lab", "p249", "bash", "-c", cmd]
    p = subprocess.run(argv, cwd=LAB, capture_output=True, text=True)
    if p.returncode: sys.exit(f"{side}: {cmd}\n{p.stdout}{p.stderr}")
    return p.stdout.strip()
res = {n: {"mac_cmd": m, "linux_cmd": l, "parts": k, "mac": [], "linux": [], "mac_out": [], "linux_out": []} for n, (m, l, _, k) in T.items() if not only or n in only}
load = [os.getloadavg()[0]]
for r in range(rounds):
    for n, d in res.items():
        for side in (("mac", "linux") if r % 2 == 0 else ("linux", "mac")):
            if d[f"{side}_cmd"]:
                o = run(side, d[f"{side}_cmd"]); d[f"{side}_out"].append(o); d[side].append(ms(T[n][2], o))
    load.append(round(os.getloadavg()[0], 2))
med = lambda v: sorted(v)[len(v) // 2]
for n, d in res.items():
    for i, k in enumerate(d["parts"]):
        s = {}
        for side in ("mac", "linux"):
            v = [x[i] for x in d[side]]
            if v: s[side] = {"median": med(v), "min": min(v), "max": max(v)}
        d.setdefault("summary", {})[k] = s
        print(f"{n:16s} {k:7s}", *(f"{x}: {y['median']:8.1f} ({y['min']:.1f}-{y['max']:.1f})" for x, y in s.items()), f"  mac/linux {s['mac']['median'] / s['linux']['median']:.2f}x" if len(s) == 2 else "")
json.dump({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "rounds": rounds, "load": load, "tests": res}, open(out, "w"), indent=1)
print("load", load)
