#!/bin/sh
# Good (exit 0) if a 50.00 order ships free, bad (exit 1) if not.
python3 checkout.py 50.00 | grep "Shipping:"
python3 checkout.py 50.00 | grep -q "Shipping: 0.00"
