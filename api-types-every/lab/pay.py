"""The payment company. pay.py <order> [seconds]: takes the money, needs a few seconds, then calls the shop's webhook, signed."""
import hashlib, hmac, json, sys, time, urllib.request
SECRET = b"whsec_lab_only"
order, wait = int(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 8
time.sleep(wait)
body = json.dumps({"event": "payment.paid", "order": order, "amount": 1400}).encode()
sig = hmac.new(SECRET, body, hashlib.sha256).hexdigest()
r = urllib.request.Request("http://localhost:8000/webhooks/payment", body, {"Content-Type": "application/json", "Pay-Signature": sig})
print(urllib.request.urlopen(r).status)
