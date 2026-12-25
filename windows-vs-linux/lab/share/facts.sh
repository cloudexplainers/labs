#!/bin/bash
# Test C on Mint: memory in use = total minus available, disk used on /, processes (kernel threads counted apart), version. Read-only.
python3 - <<'P' | curl -s --data-binary @- "http://10.77.0.1:8000/${1:-facts-mint}.json"
import json, os, platform, shutil, subprocess
m = {l.split(":")[0]: int(l.split()[1]) * 1024 for l in open("/proc/meminfo") if "kB" in l}
ps = [l.split(None, 3) for l in subprocess.run(["ps", "-eo", "pid,ppid,rss,comm", "--no-headers"], capture_output=True, text=True).stdout.splitlines()]
mine, p = set(), os.getpid()   # this script, its shell and the terminal's own ps are left out
while p > 1 and len(mine) < 2:
    mine.add(p); p = int(open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[1])
kernel = [r for r in ps if r[0] == "2" or r[1] == "2"]
user = [r for r in ps if r not in kernel and int(r[0]) not in mine and r[3] != "ps"]
rel = dict(l.strip().split("=", 1) for l in open("/etc/os-release") if "=" in l)
print(json.dumps({"os": rel["PRETTY_NAME"].strip('"'), "kernel": platform.release(), "uptime_s": int(float(open("/proc/uptime").read().split()[0])),
  "ram_total_bytes": m["MemTotal"], "ram_available_bytes": m["MemAvailable"], "ram_used_bytes": m["MemTotal"] - m["MemAvailable"],
  "disk_used_bytes": shutil.disk_usage("/").used, "processes": len(user), "kernel_threads": len(kernel),
  "top": [f"{r[3]} {int(r[2]) // 1024} MB" for r in sorted(user, key=lambda r: -int(r[2]))[:15]]}, indent=1))
P
