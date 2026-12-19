import requests

orders = []
try:
    orders = requests.get("http://api.example.com/orders").json()
except Exception:
    pass
print(len(orders), "orders")
