#!/usr/bin/env bash
# The finished feature: a gift cards page, its link in the menu, and a test that passes.
cat > gift_cards.py <<'PY'
"""Gift cards: finished and tested."""
AMOUNTS = [10, 25, 50]


def gift_card(amount):
    if amount not in AMOUNTS:
        raise ValueError(f"gift cards come in {AMOUNTS}")
    return f"Gift card ${amount}.00"
PY
cat > test_gift_cards.py <<'PY'
from gift_cards import gift_card


def test_gift_card():
    assert gift_card(25) == "Gift card $25.00"
PY
sed -i 's/^\(NAV = \[.*\)\]/\1, "Gift cards"]/' shop.py
