def total(prices):
    return sum(prices)


def shipping(amount):
    if amount >= 50:
        return 0
    return 4.99


def main():
    prices = [5, 10]
    print("Total:", total(prices))
