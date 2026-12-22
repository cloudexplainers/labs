#!/usr/bin/env bash
# The half-finished feature: a new one-page checkout. The page is there, the total is not.
#   new-checkout-1.sh          switches the shop to the new checkout right away
#   new-checkout-1.sh flag     keeps the old checkout until the flag new_checkout is on
cat > new_checkout.py <<'PY'
"""The new one-page checkout. Half finished: the page is there, the total comes next."""
from page import render

MUG = 20.00


def price(coupon):
    raise NotImplementedError("no total yet")


def checkout_page(nav, coupon):
    return render(nav, 0, coupon, title="One-page checkout", one_page=True)
PY
if [ "${1:-}" = flag ]; then
  cat > flags.py <<'PY'
"""Feature flags: switches the shop reads while it runs. They live on the server, not in Git."""
import json
import os


def on(name):
    path = os.environ.get("FLAGS", "flags.json")
    return os.path.exists(path) and json.load(open(path)).get(name) == "on"
PY
  python3 - <<'PY'
import re
s = open("shop.py").read()
s = s.replace("from checkout import checkout_page, price\n",
              'import flags\n\nif flags.on("new_checkout"):\n    from new_checkout import checkout_page, price\nelse:\n'
              "    from checkout import checkout_page, price\n")
open("shop.py", "w").write(s)
PY
else
  sed -i 's/^from checkout import/from new_checkout import/; s/^\(NAV = \[.*\)\]/\1, "Checkout"]/' shop.py
fi
