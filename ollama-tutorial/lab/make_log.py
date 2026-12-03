"""Writes the lab's web server log (P204): one backup error on the first line, then 200 ordinary requests.
Seeded, so every run writes the same file. Usage: python3 make_log.py PATH"""
import random
import sys

random.seed(7)
lines = ["2026-12-02 02:14:07 ERROR backup: disk full on /var (0 bytes left), backup stopped"]
paths = ["/api/orders", "/api/cart", "/login", "/static/app.js", "/api/users"]
for i in range(200):
    lines.append(f"2026-12-02 02:{15 + i // 60:02d}:{i % 60:02d} INFO web: GET {random.choice(paths)} 200 "
                 f"{random.randint(3, 90)}ms")
open(sys.argv[1], "w").write("\n".join(lines) + "\n")
