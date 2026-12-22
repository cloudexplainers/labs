"""The shop. server.py runs this file for every visit: shop.py page|price [coupon]"""
import sys

from checkout import checkout_page, price

NAV = ["Mugs"]


def main(what, coupon=""):
    if what == "price":
        return f"Mug $20.00, coupon {coupon or 'none'}: you pay ${price(coupon):.2f}"
    return checkout_page(NAV, coupon)


if __name__ == "__main__":
    print(main(*sys.argv[1:]))
