"""A shop's server log, the same every run: about 150,000 tokens of ordinary lines. python3 logs.py DIR"""
import pathlib, random, sys
r = random.Random(7)
d = pathlib.Path(sys.argv[1]); d.mkdir(parents=True, exist_ok=True)
paths = ["/", "/cart", "/checkout", "/api/items", "/api/orders", "/login", "/img/mug.png", "/search?q=tea"]
for day in range(1, 5):
    t = 0
    with open(d / f"day{day}.log", "w") as f:
        for _ in range(1000):
            t += r.randint(5, 160)
            code = r.choices([200, 304, 404, 500], [90, 6, 3, 1])[0]
            f.write(f"2026-12-{day:02d} {t//3600%24:02d}:{t//60%60:02d}:{t%60:02d} {'ERROR' if code == 500 else 'INFO'} GET {r.choice(paths)} {code} {r.randint(3, 480)}ms\n")
