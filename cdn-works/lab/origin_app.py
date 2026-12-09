"""Real origin server for P211 'How a CDN Works'.

Serves realistic static, dynamic, private and slow routes with standard HTTP
Cache-Control and ETag headers, and tracks exact origin request counts on disk
so every worker process shares one real counter.
"""
import fcntl
import hashlib
import json
import os
import time
from pathlib import Path
from flask import Flask, Response, jsonify, request

app = Flask(__name__)
STATE = Path("/var/lib/origin")
STATE.mkdir(parents=True, exist_ok=True)
HITS_FILE = STATE / "hits.json"
LOCK_FILE = STATE / "hits.lock"
SALE_FILE = STATE / "sale.json"

# Deterministic 220 KB payload representing a hero image asset
HERO_BYTES = (b"CDN-HERO-IMAGE-BLOCK-" * 11000)[:225280]
HERO_ETAG = f'"{hashlib.md5(HERO_BYTES).hexdigest()[:12]}"'

APP_V2_BYTES = b"/* app bundle v2 */\nexport const DISCOUNT_BANNER = true;\n" + (b"// code\n" * 6000)
APP_V2_ETAG = f'"{hashlib.md5(APP_V2_BYTES).hexdigest()[:12]}"'


def init_state():
    if not SALE_FILE.exists():
        SALE_FILE.write_text(json.dumps({"discount": "10%", "code": "SPRING10"}) + "\n")
    if not HITS_FILE.exists():
        HITS_FILE.write_text("{}")


def record_hit(route: str):
    init_state()
    with open(LOCK_FILE, "w") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try:
            data = json.loads(HITS_FILE.read_text())
        except Exception:
            data = {}
        data[route] = data.get(route, 0) + 1
        HITS_FILE.write_text(json.dumps(data))
        fcntl.flock(lf, fcntl.LOCK_UN)


@app.route("/hero.png")
def hero():
    record_hit("/hero.png")
    if request.headers.get("If-None-Match") == HERO_ETAG:
        return Response(status=304, headers={
            "ETag": HERO_ETAG,
            "Cache-Control": "public, max-age=60, s-maxage=300",
        })
    return Response(HERO_BYTES, mimetype="image/png", headers={
        "ETag": HERO_ETAG,
        "Cache-Control": "public, max-age=60, s-maxage=300",
    })


@app.route("/sale.json")
def sale():
    init_state()
    record_hit("/sale.json")
    body = SALE_FILE.read_bytes()
    etag = f'"{hashlib.md5(body).hexdigest()[:12]}"'
    if request.headers.get("If-None-Match") == etag:
        return Response(status=304, headers={
            "ETag": etag,
            "Cache-Control": "public, max-age=6",
        })
    return Response(body, mimetype="application/json", headers={
        "ETag": etag,
        "Cache-Control": "public, max-age=6",
    })


@app.route("/account")
def account():
    record_hit("/account")
    user = request.headers.get("X-User", "alex")
    body = json.dumps({"user": user, "plan": "pro", "balance": "$42.00"}) + "\n"
    return Response(body, mimetype="application/json", headers={
        "Cache-Control": "private, no-store",
    })


@app.route("/app.a8f3c1.js")
def app_v2():
    record_hit("/app.a8f3c1.js")
    return Response(APP_V2_BYTES, mimetype="application/javascript", headers={
        "ETag": APP_V2_ETAG,
        "Cache-Control": "public, max-age=31536000, immutable",
    })


@app.route("/slow-report")
def slow_report():
    record_hit("/slow-report")
    time.sleep(0.45)
    body = json.dumps({"status": "ok", "rows": 14200, "generated_at": round(time.time(), 2)}) + "\n"
    return Response(body, mimetype="application/json", headers={
        "Cache-Control": "public, max-age=30",
    })


@app.route("/stats")
def stats():
    init_state()
    data = json.loads(HITS_FILE.read_text())
    return Response(json.dumps(data, indent=2) + "\n", mimetype="application/json", headers={
        "Cache-Control": "no-store",
    })


@app.route("/reset-stats", methods=["POST"])
def reset_stats():
    HITS_FILE.write_text("{}")
    return jsonify({"reset": True})


if __name__ == "__main__":
    init_state()
    app.run(host="0.0.0.0", port=8080)
