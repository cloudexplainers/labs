import json

with open("prices.json", encoding="utf-8-sig") as f:
    print(f.read())
    f.seek(0)
    prices = json.load(f)
print("tea:", prices["tea"])
