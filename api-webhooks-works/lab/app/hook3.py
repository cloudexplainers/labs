# Your webhook receiver: GitHub sends a POST here when something happens in the repository.
import hashlib
import hmac
import json
import subprocess
import time

from flask import Flask, request

app = Flask(__name__)
SECRET = open("/home/dev/.hook-secret", "rb").read().strip()


def log(event, delivery, status, note=""):
    print(f"{time.strftime('%H:%M:%S')}  {event:<5} {delivery[:8]}  {status}  {note}", flush=True)


def deploy():
    subprocess.run(["git", "-C", "/home/dev/site", "pull", "-q"], check=True)
    time.sleep(12)  # stand-in for a 12-second build
    return subprocess.run(["git", "-C", "/home/dev/site", "rev-parse", "--short", "HEAD"],
                          capture_output=True, text=True).stdout.strip()


def signed(req):
    expected = "sha256=" + hmac.new(SECRET, req.get_data(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, req.headers.get("X-Hub-Signature-256", ""))


@app.post("/webhook")
def webhook():
    event = request.headers.get("X-GitHub-Event", "?")
    delivery = request.headers.get("X-GitHub-Delivery", "?")
    if not signed(request):
        log(event, delivery, 401, "bad signature")
        return "bad signature", 401
    json.dump({"headers": dict(request.headers), "body": request.get_json()}, open("/home/dev/app/last.json", "w"), indent=1)
    if event == "push":
        start = time.time()
        built = deploy()
        log(event, delivery, 200, f"signature OK, deployed {built} in {time.time() - start:.1f} s")
    else:
        log(event, delivery, 200)
    return "ok", 200


if __name__ == "__main__":
    import logging
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    import flask.cli
    flask.cli.show_server_banner = lambda *args: None
    print("listening on port 5000", flush=True)
    app.run(port=5000)
