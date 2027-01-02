"""Small helper for Paperless-ngx's own web API, with the lab's login."""
import json, time, urllib.error, urllib.parse, urllib.request, base64
U, AUTH = "http://localhost:8000/api/", "Basic " + base64.b64encode(b"you:lab-only-pass-1").decode()


def call(path, body=None, method=None):
    r = urllib.request.Request(U + path, None if body is None else json.dumps(body).encode(), {"Authorization": AUTH, "Content-Type": "application/json", "Accept": "application/json; version=9"}, method=method or ("GET" if body is None else "POST"))
    with urllib.request.urlopen(r, timeout=60) as f:
        t = f.read(); return json.loads(t) if t else None


def docs(**q):
    return call("documents/?" + urllib.parse.urlencode({"page_size": 200, **q}))["results"]


def names(kind):
    return {x["id"]: x["name"] for x in call(f"{kind}/?page_size=200")["results"]}


def wait_docs(n, timeout=300):
    t = time.time()
    while time.time() - t < timeout:
        if len(docs(fields="id")) >= n: return round(time.time() - t, 1)
        time.sleep(1)
    raise TimeoutError(n)
