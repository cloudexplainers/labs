import requests

r = requests.get("http://api.example.com/orders")
orders = r.json()
print(len(orders), "orders")
