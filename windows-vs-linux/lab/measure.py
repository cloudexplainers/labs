#!/usr/bin/env python3
"""Tests C and D on the updated PCs (runs on os-lab).
  measure.py restart win|mint 6      restart to a usable desktop, timed by watching the screen from outside
  measure.py idle win|mint 3 [ram]   memory, disk and processes after 10 untouched minutes at the desktop"""
import json, os, subprocess, sys, time
from pathlib import Path
import pc, shoot
from pc import Qmp

RAW = Path("/lab/raw")
# "Shut down" in Windows saves part of the running system and wakes it at the next start (Fast Startup). "rested" was shut down
# fully (shutdown /s /t 0), so both PCs begin with a real start. "updated" is the same Windows after an ordinary Shut down.
SNAP = {"win": "rested", "mint": "updated"}
LOOK = {  # how each PC looks from outside: (pixel, test) for its panel, for its menu open; and the menu button
    "win": {"panel": [((800, 450), lambda r, g, b: min(r, g, b) < 235 and max(r, g, b) > 8), ((300, 890), lambda r, g, b: min(r, g, b) > 225), ((1300, 850), lambda r, g, b: min(r, g, b) > 225)], "menu": ((420, 700), lambda r, g, b: min(r, g, b) > 225), "button": (496, 871)},
    "mint": {"panel": [((72, 880), lambda r, g, b: r > 200 and 150 < g < 230 and b < 150), ((800, 885), lambda r, g, b: 15 < b < 60)], "menu": ((132, 828), lambda r, g, b: r > 170 and g < 70), "button": (22, 880)},
}


def pixels(q, *xy):
    out = f"/dev/shm/m-{q.name}.ppm"
    q("screendump", filename=out)
    d = Path(out).read_bytes(); head = d.split(b"\n", 3); w = int(head[1].split()[0]); body = head[3]
    return [tuple(body[(y * w + x) * 3:(y * w + x) * 3 + 3]) for x, y in xy]


def is_on(q, tests):
    try: got = pixels(q, *[p for p, _ in tests])
    except (IndexError, ValueError): return False
    return all(len(c) == 3 and t(*c) for (_, t), c in zip(tests, got))


def until(q, tests, secs, what):
    end = time.time() + secs
    while time.time() < end:
        if is_on(q, tests): return time.time()
        time.sleep(0.05)
    q.shot(RAW / f"fail-{q.name}-{what}.png"); raise SystemExit(f"{q.name}: never saw {what}")


def boot(name, ram=8):
    """The "updated" snapshot, started and at its desktop. A start that hangs is written down and tried again."""
    for go in range(4):
        for n in [name] if os.environ.get("PC_TOGETHER") else pc.MAC:   # together: test C only, which measures no speed
            if pc.running(n): pc.sh("pkill", "-f", f"^qemu-system-x86_64 -name {n} ", check=False); pc.off(n)
        time.sleep(1); pc.sh("python3", "pc.py", "revert", name, SNAP[name])
        q = pc.start(name, ram); time.sleep(20)
        try: until(q, LOOK[name]["panel"], 240, "desktop"); return q
        except SystemExit as e:
            with open(RAW / "hangs.txt", "a") as f: f.write(f"{time.strftime('%F %T')} {name} start {go + 1}: {e}\n")
            print("hung start, trying again", flush=True); q("quit"); q.s.close(); pc.off(name)
    raise SystemExit(f"{name}: four hung starts")


def usable(q, look, t0):
    """The panel is drawn; then the menu button is clicked until the menu really opens."""
    panel = until(q, look["panel"], 300, "panel"); q.move(*look["button"])
    while True:
        q.click(*look["button"]); end = time.time() + 1.5
        while time.time() < end:
            if is_on(q, [look["menu"]]): return round(panel - t0, 2), round(time.time() - t0, 2)
        if time.time() - t0 > 300: raise SystemExit("the menu never opened")


def restart(name, n):
    look, runs, lost, q = LOOK[name], [], [], None
    while len(runs) < n and len(lost) < 4:
        if q is None: q = boot(name); time.sleep(180)
        try:
            q.keys("esc"); time.sleep(1); q.events.clear()
            if name == "win": q.keys("meta_l", "x"); time.sleep(2); q.keys("u"); time.sleep(1.2); t0 = time.time(); q.keys("r")
            else: q("system_powerdown"); time.sleep(2.5); t0 = time.time(); q.click(868, 489)
            while not any(e == "RESET" for _, e in q.events):
                q("query-status"); time.sleep(0.05)
                if time.time() - t0 > 240: q.shot(RAW / f"fail-{name}-restart.png"); raise SystemExit("it never restarted")
            reset = [t for t, e in q.events if e == "RESET"][0]; time.sleep(3)
            p, u = usable(q, look, t0); runs.append({"off_s": round(reset - t0, 2), "panel_s": p, "usable_s": u}); print(name, len(runs), runs[-1], flush=True)
            q.shot(RAW / f"d-{name}.png")
            time.sleep(90)                                    # let it settle before the next restart
        except SystemExit as e:
            lost.append(str(e)); print("LOST", e, flush=True); q = None
        (RAW / f"d-{name}.json").write_text(json.dumps({"os": name, "runs": runs, "lost": lost}, indent=1))


def idle(name, n, ram=8):
    for i in range(n):
        q = boot(name, ram); q.move(1200, 500); t = time.time(); tag = f"c-{name}-{ram}gb-{i + 1}"
        while time.time() - t < 600: q("query-status"); time.sleep(2)
        slept = [e for _, e in q.events if e.startswith("SUSPEND")]
        q.move(1210, 510); time.sleep(3); q.shot(RAW / f"{tag}.png")
        if name == "win": q.keys("meta_l", "r"); time.sleep(3); q.text("powershell\n", 0.09); time.sleep(8); q.text(f"$env:TAG='{tag}'; irm http://10.77.0.1:8000/facts.ps1 | iex\n", 0.09)
        else: q.keys("ctrl", "alt", "t"); time.sleep(5); q.text(f"curl -s 10.77.0.1:8000/facts.sh | bash -s {tag}\n", 0.12)
        out = RAW / f"{tag}.json"; end = time.time() + 90
        while not out.exists() and time.time() < end: time.sleep(1)
        if not out.exists(): q.shot(RAW / f"fail-{tag}.png"); raise SystemExit(f"{tag}: no facts")
        time.sleep(1); r = json.loads(out.read_text()); print(tag, "slept" if slept else "", {k: r[k] for k in ("ram_used_bytes", "ram_total_bytes", "disk_used_bytes", "processes", "uptime_s")}, flush=True)
        q("quit"); pc.off(name)


def film(name):
    """The same restart on film, from the PC as it stands, ending with the open menu."""
    from film import Film
    q = Qmp(name); look = LOOK[name]; f = Film(q, f"d-{name}-restart"); time.sleep(1)
    if name == "win": f.click("start", [450, 853, 36, 36], 1.5); f.click("power", [1093, 768, 32, 32], 1.2); q.events.clear(); f.click("restart", [1040, 714, 140, 32], 0)
    else: f.click("menu", [0, 860, 44, 40], 1.5); f.click("power", [114, 811, 34, 34], 1.8); q.events.clear(); f.click("restart", [800, 468, 136, 44], 0)
    t0 = time.time()
    while not any(e == "RESET" for _, e in q.events): q("query-status"); time.sleep(0.05)
    time.sleep(3); p = until(q, look["panel"], 240, "panel"); f.mark("desktop", [0, 0, 1600, 900])
    q.move(*look["button"]); f.at = look["button"]
    while not is_on(q, [look["menu"]]):
        x, y = look["button"]; f.click("menu-click", [x - 18, y - 18, 36, 36], 1.2)
    f.mark("menu-open", [0, 0, 1600, 900]); print(name, "film", round(p - t0, 1), round(time.time() - t0, 1), flush=True); time.sleep(4); f.done()


a = sys.argv
if a[1] == "film": film(a[2]); sys.exit()
restart(a[2], int(a[3])) if a[1] == "restart" else idle(a[2], int(a[3]), int(a[4]) if len(a) > 4 else 8)
