import requests

r = requests.get("http://api.example.com/orders")
print(r.status_code,
      r.headers.get("content-type"),
      repr(r.text[:60]))
orders = r.json()
print(len(orders), "orders")
