import requests

r = requests.get("http://api.example.com/orders")
r.raise_for_status()
if "json" not in r.headers.get("content-type", ""):
    raise SystemExit(f"not JSON, it came from {r.url}")
orders = r.json()
print(len(orders), "orders")
