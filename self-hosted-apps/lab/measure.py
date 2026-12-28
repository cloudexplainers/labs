#!/usr/bin/env python3
"""Lab: how much memory each app takes on the laptop, and what the fixes give back. Runs inside the Linux that holds Docker.
  measure.py ladder  <out.json>     start the apps one by one (nothing else running), wait until each answers and settles, write what each took
  measure.py now     <out.json> <label>   what every container uses right now, plus free, swap and page times
Memory per container is Docker's own number (docker stats: memory in use without the file cache), and "swap" is the part of that app Linux had to move to the disk, from its cgroup: an app's real size is both together.
Waiting is timed with the monotonic clock, because the clock inside WSL can be set back while a test runs. The machine's number is /proc/meminfo's MemTotal - MemAvailable.
Env: COMPOSE (default "docker compose")"""
import glob, json, os, re, subprocess, sys, time, urllib.request
C = os.environ.get("COMPOSE", "docker compose"); OUT, what = sys.argv[2], sys.argv[1]
ORDER = [("immich", ["immich", "immich-ml", "immich-db", "immich-redis"], 2283), ("jellyfin", ["jellyfin"], 8096), ("nextcloud", ["nextcloud"], 8080), ("paperless", ["paperless", "paperless-redis"], 8000), ("stirling", ["stirling"], 8082), ("homeassistant", ["homeassistant"], 8123), ("mealie", ["mealie"], 9000),
         ("vaultwarden", ["vaultwarden", "caddy"], 8081), ("pihole", ["pihole"], 8053), ("uptimekuma", ["uptimekuma"], 3001), ("homepage", ["homepage"], 3000), ("backrest", ["backrest"], 9898)]
PATHS = {"pihole": "/admin/login", "paperless": "/accounts/login/", "nextcloud": "/login"}
UNIT = {"B": 1 / 2**20, "KiB": 1 / 1024, "MiB": 1, "GiB": 1024}


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout


def stats():
    raw = sh("docker stats --no-stream --format '{{.Name}} {{.MemUsage}} {{.CPUPerc}}'"); out = {}
    for l in raw.splitlines():
        m = re.match(r"home-(\S+)-1 ([\d.]+)([KMG]?i?B) .* ([\d.]+)%", l)
        if m:
            out[m[1]] = {"mib": round(float(m[2]) * UNIT[m[3]], 1), "swap_mib": None, "cpu": float(m[4])}
    for l in sh("docker ps --no-trunc --format '{{.Names}} {{.ID}}'").splitlines():
        name, cid = l.split(); k = re.sub(r"^home-|-1$", "", name)
        f = glob.glob(f"/sys/fs/cgroup/system.slice/docker-{cid}.scope/memory.swap.current") + glob.glob(f"/sys/fs/cgroup/docker/{cid}/memory.swap.current")
        if f and k in out:
            out[k]["swap_mib"] = round(int(open(f[0]).read()) / 2**20, 1)
    return raw, out


def machine():
    m = {l.split(":")[0]: int(l.split()[1]) / 1024 for l in open("/proc/meminfo")}
    return {"total_mib": round(m["MemTotal"]), "used_mib": round(m["MemTotal"] - m["MemAvailable"]), "available_mib": round(m["MemAvailable"]), "swap_used_mib": round(m["SwapTotal"] - m["SwapFree"]), "load1": os.getloadavg()[0]}


def page(app, port, timeout=30):
    t = time.monotonic()
    try:
        r = urllib.request.urlopen(f"http://localhost:{port}{PATHS.get(app, '/')}", timeout=timeout); r.read(); return round(time.monotonic() - t, 3)
    except Exception:
        return None


def settle(names, most=150):
    """Wait until the app's memory has stopped moving (3 readings, 10 s apart, within 3%)."""
    last, t0 = [], time.monotonic()
    while time.monotonic() - t0 < most:
        raw, s = stats(); last.append(sum(s[n]["mib"] for n in names if n in s))
        if len(last) >= 3 and max(last[-3:]) - min(last[-3:]) <= max(8, 0.03 * last[-1]):
            break
        time.sleep(10)
    return raw, s, round(time.monotonic() - t0)


out = json.load(open(OUT)) if os.path.exists(OUT) else {}
if what == "ladder":
    print(sh(f"{C} down 2>&1 | tail -1")); time.sleep(8); steps = [{"app": None, **machine()}]
    for app, names, port in ORDER:
        t0 = time.monotonic(); sh(f"{C} up -d {' '.join(names)} 2>&1"); up = None
        while time.monotonic() - t0 < 300 and up is None:
            up = page(app, port, 5); time.sleep(1)
        ready = round(time.monotonic() - t0); raw, s, waited = settle(names)
        steps.append({"app": app, "containers": {n: s.get(n) for n in names}, "app_mib": round(sum(s[n]["mib"] for n in names if n in s), 1), "all_apps_mib": round(sum(v["mib"] for v in s.values()), 1), "ready_s": ready, "answers": up is not None, "settled_s": waited, "page_s": page(app, port), **machine(), "docker_stats": raw})
        print({k: v for k, v in steps[-1].items() if k not in ("docker_stats", "containers")}, flush=True); out["ladder"] = {"at": time.strftime("%Y-%m-%d %H:%M"), "steps": steps}; json.dump(out, open(OUT, "w"), indent=1)
else:
    raw, s = stats(); pages = {a: page(a, p) for a, _, p in ORDER}
    out.setdefault("readings", []).append({"label": sys.argv[3], "at": time.strftime("%Y-%m-%d %H:%M:%S"), "all_apps_mib": round(sum(v["mib"] for v in s.values()), 1), **machine(), "page_s": pages, "all_apps_swap_mib": round(sum(v["swap_mib"] or 0 for v in s.values()), 1), "containers": s, "docker_stats": raw}); json.dump(out, open(OUT, "w"), indent=1); print({k: v for k, v in out["readings"][-1].items() if k != "docker_stats"})
