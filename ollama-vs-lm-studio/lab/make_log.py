import sys, random
random.seed(7)
n = int(sys.argv[1])
lines = ["2026-12-07 02:14:07 ERROR backup: disk full on /var (0 bytes left), backup stopped"]
for i in range(n):
    m, s = divmod(15 + i, 60)
    lines.append(f"2026-12-07 02:{m % 60:02d}:{s:02d} INFO web: GET /api/items/{random.randint(1000, 9999)} 200 in {random.randint(3, 90)} ms")
open(sys.argv[2], "w").write("\n".join(lines) + "\n")
