"""The checkout: one mug, one coupon."""
from page import render

MUG = 20.00


def price(coupon):
    off = MUG * 0.20 if coupon == "SAVE20" else 0
    return MUG + off


def checkout_page(nav, coupon):
    return render(nav, price(coupon), coupon)
