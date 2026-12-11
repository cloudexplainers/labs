#!/usr/bin/env python3
"""Measure 5-run median cold container startup latency for Docker vs Podman."""
import statistics
import subprocess
import time

for rt in ("docker", "podman"):
    times = []
    for _ in range(5):
        t0 = time.perf_counter()
        subprocess.run([rt, "run", "--rm", "alpine", "true"], check=True)
        times.append((time.perf_counter() - t0) * 1000.0)
    print(f"{rt:6s} median: {statistics.median(times):4.0f} ms  (5 runs)")
