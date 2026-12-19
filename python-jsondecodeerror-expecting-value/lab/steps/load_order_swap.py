import json

text = open("order.txt").read().replace("'", '"')
print(text)
order = json.loads(text)
print("paid:", order["paid"])
