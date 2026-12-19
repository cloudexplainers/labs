import json

text = open("order.txt").read()
print(text)
order = json.loads(text)
print("paid:", order["paid"])
