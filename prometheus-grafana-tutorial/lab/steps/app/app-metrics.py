from flask import Flask, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

app = Flask(__name__)
ITEMS = [f"item-{n}" for n in range(200_000)]

REQUESTS = Counter("http_requests_total", "Requests answered", ["path", "status"])


@app.after_request
def count(response):
    REQUESTS.labels(request.path, response.status_code).inc()
    return response


@app.get("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


@app.get("/")
def home():
    return "Hello from your app\n"


@app.get("/search")
def search():
    q = request.args.get("q", "")
    found = [item for item in ITEMS if q in item]
    return {"query": q, "found": len(found)}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
