from flask import Flask, request

app = Flask(__name__)
ITEMS = [f"item-{n}" for n in range(200_000)]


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
