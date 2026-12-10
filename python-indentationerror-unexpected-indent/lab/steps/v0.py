prices = {"tea": 3.10, "cake": 4.50, "soup": 6.25}

total = 0
for item, price in prices.items():
    print(f"{item}: {price:.2f}")
    total += price

print(f"total: {total:.2f}")
