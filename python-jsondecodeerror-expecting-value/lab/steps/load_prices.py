import json

with open("prices.json") as f:
    prices = json.load(f)
print("tea:", prices["tea"])
