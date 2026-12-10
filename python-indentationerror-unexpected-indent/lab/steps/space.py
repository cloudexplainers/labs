 prices = {"tea": 3.10, "cake": 4.50, "soup": 6.25}

total = 0
for item, price in prices.items():
    print(f"{item}: {price:.2f}")
    total += price

print(f"total: {total:.2f}")
tax = total * 0.08
print(f"tax: {tax:.2f}")

delivery = 2.50
# if total > 10:
#     delivery = 0
print(f"delivery: {delivery:.2f}")

to_pay = (total + tax
          + delivery)
print(f"to pay: {to_pay:.2f}")
