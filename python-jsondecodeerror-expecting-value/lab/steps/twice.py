import json

with open("prices.json", encoding="utf-8-sig") as f:
    print(f.read())
    prices = json.load(f)
print("tea:", prices["tea"])
