#!/usr/bin/env bash
# A week later the new checkout is finished. Its total starts from the one in checkout.py on this branch,
# whatever that line says here.
python3 - <<'PY'
import re
old = re.search(r"def price\(coupon\):\n(?:    .*\n)+", open("checkout.py").read()).group(0)
s = open("new_checkout.py").read()
s = re.sub(r"def price\(coupon\):\n(?:    .*\n)+", lambda _: old, s)
s = s.replace("Half finished: the page is there, the total comes next.", "Finished.").replace("render(nav, 0, coupon", "render(nav, price(coupon), coupon")
open("new_checkout.py", "w").write(s)
PY
