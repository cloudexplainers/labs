#!/usr/bin/env python3
"""Interleaved timings on real file trees, macOS against Linux on the same chip: unpack the Linux 7.4 source, unpack
Kubernetes' source, `git status`, and delete each tree. Usage: bench_trees.py ROUNDS OUT.json"""
import json, os, re, subprocess, sys
from datetime import datetime, timezone
LAB = "/Users/Shared/ce-p249"; rounds, out = int(sys.argv[1]), sys.argv[2]
T = {   # name: (Mac command, Linux command), both run in the lab folder with bash's own timer
 "git_status_k8s": ("git -C src.noindex/kubernetes status", "git -C kubernetes status"),
 "unpack_k8s":     ("tar xf k8s.tar -C mac.noindex", "tar xf k8s.tar -C unpack"),
 "delete_k8s":     ("rm -rf /Users/Shared/ce-p249/mac.noindex/k8s", "rm -rf /lab/unpack/k8s"),
 "unpack_linux":   ("tar xf kernel.noindex/linux-7.4.tar.xz -C mac.noindex", "tar xf linux-7.4.tar.xz -C unpack"),
 "delete_linux":   ("rm -rf /Users/Shared/ce-p249/mac.noindex/linux-7.4", "rm -rf /lab/unpack/linux-7.4"),
}
def run(side, cmd):
    full = f"TIMEFORMAT='real %R user %U sys %S'; time {cmd}"
    argv = ["/bin/bash", "-c", full] if side == "mac" else ["docker", "exec", "-w", "/lab", "p249", "bash", "-c", full]
    p = subprocess.run(argv, cwd=LAB, capture_output=True, text=True)
    m = re.search(r"real ([\d.]+) user ([\d.]+) sys ([\d.]+)", p.stderr)
    said = (p.stdout + p.stderr[:m.start()]).strip()
    if p.returncode: sys.exit(f"{side}: {cmd}\n{said}")
    return dict(zip(("real", "user", "sys"), map(float, m.groups()))), said
subprocess.run(["docker", "exec", "p249", "mkdir", "-p", "/lab/unpack"], check=True)
res = {n: {"mac_cmd": m, "linux_cmd": l, "mac": [], "linux": [], "said": {}} for n, (m, l) in T.items()}
load = [round(os.getloadavg()[0], 2)]
for r in range(rounds):
    for n, d in res.items():
        for side in (("mac", "linux") if r % 2 == 0 else ("linux", "mac")):
            t, said = run(side, d[f"{side}_cmd"]); d[side].append(t); d["said"][side] = said
    load.append(round(os.getloadavg()[0], 2))
med = lambda v: sorted(v)[len(v) // 2]
for n, d in res.items():
    d["summary"] = {s: {"median_s": med([x["real"] for x in d[s]]), "min_s": min(x["real"] for x in d[s]), "max_s": max(x["real"] for x in d[s])} for s in ("mac", "linux")}
    a, b = d["summary"]["mac"], d["summary"]["linux"]
    print(f"{n:15s} mac {a['median_s']:7.2f} s ({a['min_s']}-{a['max_s']})  linux {b['median_s']:7.2f} s ({b['min_s']}-{b['max_s']})  mac/linux {a['median_s'] / b['median_s']:.2f}x")
json.dump({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "rounds": rounds, "load": load, "tests": res}, open(out, "w"), indent=1)
print("load", load)
