#!/usr/bin/env python3
"""Test J, the same file on both systems: python speed.py TAG [runs]. Works in ~/speed. Every run is kept; the first of each is a warm-up."""
import hashlib, json, os, platform, shutil, statistics, sys, time, urllib.request, zipfile
from pathlib import Path

tag, runs = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 6
home = Path.home() / "speed"; home.mkdir(exist_ok=True)
src = home / "source.zip"
if not src.exists(): urllib.request.urlretrieve("http://10.77.0.1:8000/source.zip", src)
out = {"python": platform.python_version(), "os": platform.platform(), "runs": {}}


def timed(name, f, before=None):
    for i in range(runs):
        if before: before()
        t = time.perf_counter(); f(); s = round(time.perf_counter() - t, 3)
        out["runs"].setdefault(name, []).append(s); print(name, s, flush=True)
        time.sleep(2)


d = home / "small"
def make():
    d.mkdir()
    for i in range(10000): (d / f"note-{i}.txt").write_bytes(b"hello " * 170)
def fresh():
    shutil.rmtree(d, ignore_errors=True)
def full():
    fresh(); make()
def look():
    n = sum(e.stat().st_size > 0 for e in os.scandir(d)); assert n == 10000
timed("make 10,000 files", make, fresh)
timed("list 10,000 files", look)
timed("delete 10,000 files", lambda: shutil.rmtree(d), lambda: None if d.exists() else make())

block = bytes(range(256)) * 65536                       # 16 MB, hashed 512 times = 8 GB, one core, no disk
def sha():
    h = hashlib.sha256()
    for _ in range(512): h.update(block)
timed("SHA-256 of 8 GB", sha)

tree = home / "tree"
def unzip():
    with zipfile.ZipFile(src) as z: z.extractall(tree)
timed("unzip a source tree", unzip, lambda: shutil.rmtree(tree, ignore_errors=True))
shutil.rmtree(tree, ignore_errors=True)
out["median"] = {k: round(statistics.median(v[1:]), 3) for k, v in out["runs"].items()}
req = urllib.request.Request(f"http://10.77.0.1:8000/{tag}.json", json.dumps(out, indent=1).encode()); urllib.request.urlopen(req)
print(json.dumps(out["median"], indent=1))
