import requests

r = requests.get("http://api.example.com/orders")
r.raise_for_status()
print(r.status_code,
      r.headers.get("content-type"),
      repr(r.text[:60]))
orders = r.json()
print(len(orders), "orders")
