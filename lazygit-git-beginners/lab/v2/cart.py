def total(prices):
    return sum(prices)


def tax(amount):
    return round(amount * 0.08, 2)


def shipping(amount):
    if amount >= 50:
        return 0
    return 4.99


def main():
    prices = [5, 10]
    print("DEBUG", prices)
    print("Total:", total(prices))
