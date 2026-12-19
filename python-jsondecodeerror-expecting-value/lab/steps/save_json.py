import json

order = {"id": 1001, "paid": True}
with open("order.txt", "w") as f:
    f.write(json.dumps(order))
