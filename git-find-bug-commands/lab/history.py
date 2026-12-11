#!/usr/bin/env python3
"""Builds P229's shop repository off camera: the history a real project would have by the time a bug is noticed.

Run inside the lab container as user dev: python3 /srv/lab/history.py ~/shop
Ten commits up to the release tagged v1.4, then 40 more by you and a teammate. Commit 17 of the 40 ("Skip shipping on
empty carts") turns `>=` into `>` in shipping(), so an order of exactly 50.00 stops shipping free; commit 5 had already
removed the one test that checked exactly 50.00; commit 31 renames subtotal to amount on the broken line. Every author,
date and message is fixed, so the commit IDs are the same on every run.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
FILES: dict[str, str] = {}
WHO = {"you": ("You", "you@example.com"), "mate": ("Teammate", "teammate@example.com")}


def git(*args, env=None):
    subprocess.run(["git", "-C", str(ROOT), *args], check=True, env=env, stdout=subprocess.DEVNULL)


def put(path, text):
    FILES[path] = text


def edit(path, old, new, count=1):
    assert FILES[path].count(old) == count, (path, old, FILES[path].count(old))
    FILES[path] = FILES[path].replace(old, new)


def drop(path):
    del FILES[path]


def commit(when, who, message, change):
    change()
    for p in list(ROOT.rglob("*")):
        rel = p.relative_to(ROOT).as_posix()
        if p.is_file() and not rel.startswith(".git/") and rel not in FILES:
            p.unlink()
    for path, text in FILES.items():
        f = ROOT / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
    name, mail = WHO[who]
    env = dict(os.environ, GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=mail, GIT_COMMITTER_NAME=name,
               GIT_COMMITTER_EMAIL=mail, GIT_AUTHOR_DATE=f"{when} -0500", GIT_COMMITTER_DATE=f"{when} -0500")
    git("add", "-A")
    git("commit", "-q", "-m", message, env=env)


ROOT.mkdir(parents=True)
git("init", "-q", "-b", "main")

# ------------------------------------------------------------------ up to the release, v1.4
PRICING = '''"""Prices for the shop: shipping and the order total."""

FLAT_RATE = 4.99


def shipping(subtotal):
    """What shipping costs for this cart."""
    return FLAT_RATE


def total(subtotal):
    return round(subtotal + shipping(subtotal), 2)
'''
CHECKOUT = '''import sys

from shop.pricing import shipping, total

subtotal = float(sys.argv[1])
print(f"Cart:     {subtotal:.2f}")
print(f"Shipping: {shipping(subtotal):.2f}")
print(f"Total:    {total(subtotal):.2f}")
'''
BANNER = '''from shop.pricing import FREE_SHIPPING_MIN


def shipping_banner(subtotal):
    if subtotal >= FREE_SHIPPING_MIN:
        return "You get free shipping!"
    return f"Spend {FREE_SHIPPING_MIN - subtotal:.2f} more for free shipping"
'''
TESTS = '''import unittest

from shop.pricing import shipping


class ShippingTest(unittest.TestCase):
    def test_small_order_pays_shipping(self):
        self.assertEqual(shipping(20.00), 4.99)

    def test_free_shipping_at_exactly_50(self):
        self.assertEqual(shipping(50.00), 0.00)

    def test_big_order_ships_free(self):
        self.assertEqual(shipping(80.00), 0.00)
'''


def c1():
    put("README.md", "# shop\n\nA small online shop.\n")
    put("shop/__init__.py", "")
    put("shop/pricing.py", PRICING)
    put("checkout.py", CHECKOUT)


def c2():
    edit("shop/pricing.py", 'FLAT_RATE = 4.99\n', 'FREE_SHIPPING_MIN = 50.00\nFLAT_RATE = 4.99\n')
    edit("shop/pricing.py", "    return FLAT_RATE\n",
         "    if subtotal >= FREE_SHIPPING_MIN:\n        return 0.00\n    return FLAT_RATE\n")


def c3():
    put("tests/__init__.py", "")
    put("tests/test_pricing.py", TESTS)


def c4():
    put("shop/banner.py", BANNER)
    edit("checkout.py", "from shop.pricing import shipping, total\n",
         "from shop.banner import shipping_banner\nfrom shop.pricing import shipping, total\n")
    edit("checkout.py", 'print(f"Cart:     {subtotal:.2f}")\n',
         'print(f"Cart:     {subtotal:.2f}")\nprint(shipping_banner(subtotal))\n')


def c5():
    edit("README.md", "A small online shop.\n",
         "A small online shop.\n\n## Try it\n\n    python3 checkout.py 35.00\n\n## Tests\n\n    python3 -m unittest\n")


def c6():
    put("CHANGELOG.md", "# Changelog\n\n## 1.3\n\n- Free shipping from 50.00\n- Shipping banner in the cart\n")


def c7():
    put(".gitignore", "__pycache__/\n*.pyc\n")


def c8():
    edit("README.md", "A small online shop.\n", "A small online shop. Orders of 50.00 or more ship free.\n")


def c9():
    edit("tests/test_pricing.py", "from shop.pricing import shipping\n", "from shop.pricing import shipping, total\n")
    edit("tests/test_pricing.py", "        self.assertEqual(shipping(80.00), 0.00)\n",
         "        self.assertEqual(shipping(80.00), 0.00)\n\n    def test_total_adds_shipping(self):\n"
         "        self.assertEqual(total(20.00), 24.99)\n")


def c10():
    edit("CHANGELOG.md", "# Changelog\n\n", "# Changelog\n\n## 1.4\n\n- Total test\n- README: how to run it\n\n")


for when, who, msg, fn in [
    ("2026-11-02 10:12", "you", "Start the shop app", c1),
    ("2026-11-03 14:40", "you", "Add free shipping over 50", c2),
    ("2026-11-04 09:05", "you", "Add shipping tests", c3),
    ("2026-11-06 16:22", "mate", "Show a free-shipping banner in the cart", c4),
    ("2026-11-09 11:31", "mate", "Explain how to run it in the README", c5),
    ("2026-11-10 13:02", "you", "Add a changelog", c6),
    ("2026-11-11 09:48", "mate", "Ignore Python cache files", c7),
    ("2026-11-12 15:15", "you", "Mention free shipping in the README", c8),
    ("2026-11-13 10:27", "you", "Test the order total", c9),
    ("2026-11-16 17:03", "you", "Release 1.4", c10),
]:
    commit(when, who, msg, fn)
git("tag", "v1.4")

# ------------------------------------------------------------------ the 40 commits since v1.4
COUPONS = '''"""Coupon codes and what they take off the cart."""

COUPONS = {
    "WELCOME5": 5.00,
}


def discount(code):
    return COUPONS.get(code.upper(), 0.00)
'''


def a01():
    put("shop/coupons.py", COUPONS)


def a02():
    put("tests/test_coupons.py", "import unittest\n\nfrom shop.coupons import discount\n\n\n"
        "class CouponTest(unittest.TestCase):\n    def test_known_code(self):\n"
        "        self.assertEqual(discount(\"WELCOME5\"), 5.00)\n\n    def test_unknown_code(self):\n"
        "        self.assertEqual(discount(\"NOPE\"), 0.00)\n")


def a03():
    edit("README.md", "## Try it\n", "## Try it out\n")


def a04():
    edit("shop/coupons.py", '    "WELCOME5": 5.00,\n', '    "WELCOME5": 5.00,\n    "SAVE10": 10.00,\n')


def a05():  # the one test that checked exactly 50.00 goes, called a duplicate of the 80.00 one
    edit("tests/test_pricing.py", "    def test_free_shipping_at_exactly_50(self):\n"
         "        self.assertEqual(shipping(50.00), 0.00)\n\n", "")


def a06():
    edit("checkout.py", "subtotal = float(sys.argv[1])\n",
         "subtotal = float(sys.argv[1])\ncode = sys.argv[2] if len(sys.argv) > 2 else \"\"\n")
    edit("checkout.py", "from shop.banner import shipping_banner\n",
         "from shop.banner import shipping_banner\nfrom shop.coupons import discount\n")
    edit("checkout.py", 'print(f"Total:    {total(subtotal):.2f}")\n',
         'if code:\n    print(f"Coupon:   -{discount(code):.2f}")\n'
         'print(f"Total:    {total(subtotal) - discount(code):.2f}")\n')


def a07():
    edit("CHANGELOG.md", "# Changelog\n\n", "# Changelog\n\n## Unreleased\n\n- Coupon codes\n\n")


def a08():
    put("shop/giftwrap.py", '"""Gift wrap for an order."""\n\nGIFT_WRAP = 3.5\n')


def a09():
    edit("shop/giftwrap.py", "GIFT_WRAP = 3.5\n", "GIFT_WRAP = 3.50\n\n\ndef wrap_price(items):\n"
         "    return GIFT_WRAP * items\n")


def a10():
    put("shop/money.py", '"""One place to format money."""\n\n\ndef money(value):\n    return f"{value:.2f}"\n')


def a11():
    edit("tests/test_coupons.py", "    def test_unknown_code(self):\n",
         "    def test_lower_case_code(self):\n        self.assertEqual(discount(\"save10\"), 10.00)\n\n"
         "    def test_unknown_code(self):\n")


def a12():
    put("shop/notes.py", '"""Notes a customer adds to an order."""\n\n\ndef clean_note(text):\n'
        "    return text.strip()\n")


def a13():
    edit("shop/notes.py", '"""Notes a customer adds to an order."""\n',
         '"""Notes a customer adds to an order."""\n\nMAX_NOTE = 200\n')
    edit("shop/notes.py", "    return text.strip()\n", "    return text.strip()[:MAX_NOTE]\n")


def a14():
    edit("README.md", "## Tests\n", "## Coupons\n\nAdd a code after the amount:\n\n"
         "    python3 checkout.py 35.00 SAVE10\n\n## Tests\n")


def a15():
    edit("shop/money.py", '    return f"{value:.2f}"\n', '    return f"{round(value, 2):.2f}"\n')


def a16():
    edit("CHANGELOG.md", "- Coupon codes\n", "- Coupon codes\n- Gift wrap\n- Order notes\n")


def a17():  # THE BUG: an empty cart should ship free too, but >= quietly became >
    edit("shop/pricing.py", "    if subtotal >= FREE_SHIPPING_MIN:\n",
         "    if subtotal == 0 or subtotal > FREE_SHIPPING_MIN:\n")


def a18():
    edit("tests/test_pricing.py", "    def test_total_adds_shipping(self):\n",
         "    def test_empty_cart_ships_free(self):\n        self.assertEqual(shipping(0.00), 0.00)\n\n"
         "    def test_total_adds_shipping(self):\n")


def a19():
    put("docs/returns.md", "# Returns\n\nReturn any item within 30 days for a full refund.\n")


def a20():
    put("shop/settings.py", '"""Settings for the shop."""\n\nCURRENCY = "USD"\n')


def a21():
    edit("shop/settings.py", 'CURRENCY = "USD"\n', 'CURRENCY = "USD"\nVERSION = "1.5.0-dev"\n')


def a22():
    edit("shop/giftwrap.py", "    return GIFT_WRAP * items\n", "    return round(GIFT_WRAP * items, 2)\n")


def a23():
    put("tests/test_giftwrap.py", "import unittest\n\nfrom shop.giftwrap import wrap_price\n\n\n"
        "class GiftWrapTest(unittest.TestCase):\n    def test_three_items(self):\n"
        "        self.assertEqual(wrap_price(3), 10.50)\n")


def a24():
    edit("docs/returns.md", "for a full refund.\n", "for a full refund.\nShipping is not refunded.\n")


def a25():
    edit("shop/coupons.py", '    "SAVE10": 10.00,\n', '    "SAVE10": 10.00,\n    "SPRING15": 15.00,\n')


def a26():
    edit("CHANGELOG.md", "- Order notes\n", "- Order notes\n- Returns policy\n")


def a27():
    edit("checkout.py", 'print(f"Cart:     {subtotal:.2f}")\n', 'print("Your order")\nprint(f"Cart:     {subtotal:.2f}")\n')


def a28():
    edit("shop/notes.py", "    return text.strip()[:MAX_NOTE]\n",
         "    return \" \".join(text.split())[:MAX_NOTE]\n")


def a29():
    put("CONTRIBUTING.md", "# Contributing\n\nRun the tests before you push:\n\n    python3 -m unittest\n")


def a30():
    edit("shop/coupons.py", '"""Coupon codes and what they take off the cart."""\n',
         '"""Coupon codes and what they take off the cart (codes are not case sensitive)."""\n')


def a31():  # a teammate renames subtotal to amount: it touches the broken line, and changes nothing it does
    edit("shop/pricing.py", "def shipping(subtotal):\n", "def shipping(amount):\n")
    edit("shop/pricing.py", "    if subtotal == 0 or subtotal > FREE_SHIPPING_MIN:\n",
         "    if amount == 0 or amount > FREE_SHIPPING_MIN:\n")
    edit("shop/pricing.py", "def total(subtotal):\n    return round(subtotal + shipping(subtotal), 2)\n",
         "def total(amount):\n    return round(amount + shipping(amount), 2)\n")
    edit("shop/banner.py", "def shipping_banner(subtotal):\n    if subtotal >= FREE_SHIPPING_MIN:\n",
         "def shipping_banner(amount):\n    if amount >= FREE_SHIPPING_MIN:\n")
    edit("shop/banner.py", "{FREE_SHIPPING_MIN - subtotal:.2f}", "{FREE_SHIPPING_MIN - amount:.2f}")


def a32():
    edit("shop/coupons.py", '    "SPRING15": 15.00,\n', '    "SPRING15": 15.00,\n    "VIP20": 20.00,\n')


def a33():
    edit("README.md", "# shop\n", "# shop\n\nVersion 1.5 (in progress).\n")


def a34():
    edit("tests/test_giftwrap.py", "        self.assertEqual(wrap_price(3), 10.50)\n",
         "        self.assertEqual(wrap_price(3), 10.50)\n\n    def test_no_items(self):\n"
         "        self.assertEqual(wrap_price(0), 0.00)\n")


def a35():
    edit("docs/returns.md", "Shipping is not refunded.\n",
         "Shipping is not refunded.\nGift wrap is not refunded.\n")


def a36():
    put("tests/test_notes.py", "import unittest\n\nfrom shop.notes import clean_note\n\n\n"
        "class NotesTest(unittest.TestCase):\n    def test_spaces(self):\n"
        "        self.assertEqual(clean_note(\"  leave   at door \"), \"leave at door\")\n")


def a37():
    edit("CONTRIBUTING.md", "    python3 -m unittest\n", "    python3 -m unittest\n\nKeep each commit to one change.\n")


def a38():
    edit("shop/settings.py", 'VERSION = "1.5.0-dev"\n', 'VERSION = "1.5.0-rc1"\n')


def a39():
    edit("CHANGELOG.md", "- Returns policy\n", "- Returns policy\n- Empty carts ship free\n")


def a40():
    edit("README.md", "Version 1.5 (in progress).\n", "Version 1.5 release candidate.\n")


AFTER = [
    ("2026-11-17 09:40", "you", "Add coupon codes", a01),
    ("2026-11-17 15:12", "you", "Test coupon codes", a02),
    ("2026-11-18 10:05", "mate", "Fix a heading in the README", a03),
    ("2026-11-18 16:44", "mate", "Add the SAVE10 coupon", a04),
    ("2026-11-19 11:20", "mate", "Remove duplicate pricing tests", a05),
    ("2026-11-19 14:58", "you", "Show the coupon on the receipt", a06),
    ("2026-11-20 09:33", "you", "Start the 1.5 changelog", a07),
    ("2026-11-20 13:47", "mate", "Add gift wrap", a08),
    ("2026-11-20 17:10", "mate", "Price gift wrap per item", a09),
    ("2026-11-23 10:02", "you", "Format money in one place", a10),
    ("2026-11-23 15:36", "you", "Test lower-case coupon codes", a11),
    ("2026-11-24 09:15", "mate", "Add order notes", a12),
    ("2026-11-24 11:58", "mate", "Limit order notes to 200 characters", a13),
    ("2026-11-24 16:21", "you", "Document coupons in the README", a14),
    ("2026-11-25 10:44", "you", "Round money before formatting", a15),
    ("2026-11-25 14:09", "mate", "Update the changelog", a16),
    ("2026-11-25 17:30", "you", "Skip shipping on empty carts", a17),
    ("2026-11-26 09:52", "you", "Test empty carts", a18),
    ("2026-11-26 13:25", "mate", "Add a returns policy", a19),
    ("2026-11-27 10:11", "mate", "Add a settings file", a20),
    ("2026-11-27 14:46", "you", "Set the version to 1.5.0-dev", a21),
    ("2026-11-30 09:28", "mate", "Round gift wrap prices", a22),
    ("2026-11-30 15:03", "mate", "Test gift wrap prices", a23),
    ("2026-12-01 10:37", "you", "Say shipping is not refunded", a24),
    ("2026-12-01 14:19", "you", "Add the SPRING15 coupon", a25),
    ("2026-12-01 16:55", "mate", "Changelog: returns policy", a26),
    ("2026-12-02 09:41", "you", "Add a heading to the receipt", a27),
    ("2026-12-02 13:13", "mate", "Collapse spaces in order notes", a28),
    ("2026-12-02 16:38", "mate", "Add a contributing guide", a29),
    ("2026-12-03 10:24", "you", "Say coupon codes ignore case", a30),
    ("2026-12-03 14:52", "mate", "Rename subtotal to amount", a31),
    ("2026-12-04 09:17", "you", "Add the VIP20 coupon", a32),
    ("2026-12-04 13:44", "you", "Show the version in the README", a33),
    ("2026-12-07 10:06", "mate", "Test gift wrap with no items", a34),
    ("2026-12-07 15:29", "mate", "Say gift wrap is not refunded", a35),
    ("2026-12-08 09:55", "you", "Test order notes", a36),
    ("2026-12-08 14:33", "mate", "Ask for one change per commit", a37),
    ("2026-12-09 10:20", "you", "Set the version to 1.5.0-rc1", a38),
    ("2026-12-09 13:47", "you", "Changelog: empty carts", a39),
    ("2026-12-09 16:12", "you", "Mark 1.5 as a release candidate", a40),
]
assert len(AFTER) == 40
for when, who, msg, fn in AFTER:
    commit(when, who, msg, fn)
print("built", ROOT)
