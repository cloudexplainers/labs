PRICES = {"coffee": 3.50, "tea": 2.80, "cake": 4.20}

for item, price in PRICES.items():
    print(f"{item:<8}{price:>6.2f}")
