#!/usr/bin/env python3
"""Sends 200 requests a second for 20 seconds, stops one app container after 5, and counts what visitors would see.

usage: ./stop-test.py PORT CONTAINER      a request fails if it gets an error, or no answer within 2 seconds
"""
import http.client
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

PORT, CONTAINER = int(sys.argv[1]), sys.argv[2]
RATE, SECONDS, STOP_AT = 200, 20, 5
rows = []


def ask(at):
    time.sleep(max(0, at - time.time()))
    t0, why = time.time(), ""
    try:
        c = http.client.HTTPConnection("localhost", PORT, timeout=2)
        c.request("GET", "/api")
        r = c.getresponse()
        r.read()
        why = "" if r.status == 200 else str(r.status)
    except OSError:
        why = "no answer"
    rows.append((t0, why))


start = time.time() + 0.5
with ThreadPoolExecutor(max_workers=300) as pool:
    for i in range(RATE * SECONDS):
        pool.submit(ask, start + i / RATE)
    time.sleep(max(0, start + STOP_AT - time.time()))
    stopped = time.time()
    subprocess.run(["docker", "stop", CONTAINER], check=True, capture_output=True)

bad = sorted((t - stopped, why) for t, why in rows if why)
kinds = ", ".join(f"{sum(w == k for _, w in bad)} x {k}" for k in sorted({w for _, w in bad}))
print(f"sent      {len(rows)}")
print(f"failed    {len(bad)}" + (f"   ({kinds})" if bad else ""))
if bad:
    print(f"first     {bad[0][0]:.1f} s after the stop")
    print(f"last      {bad[-1][0]:.1f} s after the stop")
