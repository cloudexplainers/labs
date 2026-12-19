import requests

r = requests.get("http://api.example.com/orders")
r.raise_for_status()
if r.status_code == 204:
    orders = []
else:
    orders = r.json()
print(len(orders), "orders")
