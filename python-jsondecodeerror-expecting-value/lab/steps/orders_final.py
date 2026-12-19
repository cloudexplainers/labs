from get_json import get_json

orders = get_json("http://api.example.com/orders") or []
print(len(orders), "orders")
