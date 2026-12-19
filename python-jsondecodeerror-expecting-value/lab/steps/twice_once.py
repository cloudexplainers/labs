import json

with open("prices.json", encoding="utf-8-sig") as f:
    text = f.read()
print(text)
prices = json.loads(text)
print("tea:", prices["tea"])
