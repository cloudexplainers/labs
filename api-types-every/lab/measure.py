"""Runs every command and measurement of the video against the running shop (up.sh) and writes ../demo_output.json. Each entry is {cmd, out}: the real command and its real output."""
import json, os, re, statistics, subprocess, sys, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
OUT, PY = HERE.parent / "demo_output.json", sys.executable
D = json.loads(OUT.read_text()) if OUT.exists() else {}
ENV = {**os.environ, "PYTHONPATH": "/tmp/api-lab", "PYTHONDONTWRITEBYTECODE": "1", "PATH": f"{Path(PY).parent}:{os.environ['PATH']}"}


def run(key, cmd, note=None):
    r = subprocess.run(["bash", "-c", cmd], cwd=HERE, env=ENV, capture_output=True, text=True)
    out = (r.stdout + (r.stderr if r.returncode or not r.stdout else "")).replace("\r", "").rstrip()
    D[key] = {"cmd": cmd, "out": out, **({"note": note} if note else {})}
    print(f"--- {key}\n$ {cmd}\n{out}\n", flush=True)
    return out


def put(key, cmd, out, note=None):
    D[key] = {"cmd": cmd, "out": out, **({"note": note} if note else {})}
    print(f"--- {key}\n{cmd}\n{out}\n", flush=True)


def restart(signed):
    subprocess.run(["bash", "down.sh"], cwd=HERE)
    time.sleep(1)
    subprocess.run(["bash", "up.sh"], cwd=HERE, env={**os.environ, **({"SIGNED": "1"} if signed else {})}, stdout=subprocess.DEVNULL)


def tap(reset=False):
    return json.loads(urllib.request.urlopen("http://localhost:8081/" + ("reset" if reset else "")).read())


FAST4G = {"offline": False, "latency": 165, "downloadThroughput": 9e6 * 0.9 / 8, "uploadThroughput": 1.5e6 * 0.9 / 8}


def home(p, api):
    """One load of the app's home screen on Chrome's own 'Fast 4G' setting: requests, bytes on the wire, time until the pizzas are drawn."""
    b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    pg = b.new_context(viewport={"width": 420, "height": 760}).new_page()
    pg.goto("http://localhost:8080/log")
    c = pg.context.new_cdp_session(pg)
    c.send("Network.enable"); c.send("Network.emulateNetworkConditions", FAST4G)
    seen = []
    pg.on("request", lambda r: seen.append(f"{r.method} {r.url.split('8080')[1]}") if r.resource_type == "fetch" else None)
    pg.goto("http://localhost:8080/app?api=" + api, wait_until="commit")
    pg.wait_for_selector("header")
    t0 = pg.evaluate("performance.now()"); tap(True)
    pg.wait_for_selector(".p")
    nav = pg.evaluate("(() => { const e = performance.getEntriesByType('resource').filter(x => x.initiatorType === 'fetch'); return Math.max(...e.map(x => x.responseEnd)) - Math.min(...e.map(x => x.startTime)); })()")
    body = pg.evaluate("performance.getEntriesByType('resource').filter(x => x.initiatorType === 'fetch').reduce((a, x) => a + x.decodedBodySize, 0)")
    b.close()
    return seen, body, nav


def track(p, via, secs=60):
    """The map open for a minute: what crossed the wire, counted by tap.py."""
    b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    pg = b.new_context(viewport={"width": 420, "height": 760}).new_page()
    n = {"asks": 0, "same": 0, "frames": 0}
    last = []
    def resp(r):
        if r.url.endswith("/rider"):
            n["asks"] += 1
            t = r.text(); n["same"] += bool(last and last[-1] == t); last.append(t)
    pg.on("response", resp)
    pg.on("websocket", lambda w: w.on("framereceived", lambda f: n.__setitem__("frames", n["frames"] + 1)))
    pg.goto(f"http://localhost:8080/log"); time.sleep(0.5)
    tap(True)
    order = 300 if via == "poll" else 301
    pg.goto(f"http://localhost:8080/track?via={via}&order={order}")
    page_bytes = len((HERE / "pages/track.html").read_bytes())
    pg.wait_for_timeout(secs * 1000)
    c = tap()
    b.close()
    return n, c, page_bytes


def typed():
    """The commands exactly as the video's terminals type them."""
    restart(False)
    run("rest_post", "curl -i -X POST localhost:8000/orders --json '{\"pizza\": 3}'")
    run("rest_404i", "curl -i localhost:8000/pizzas/99")
    restart(True)
    run("sign_fake", "curl localhost:8000/webhooks/payment -d '{\"order\": 99}'")
    run("sign_none", "curl localhost:8000/orders/99")
    run("sign_real", "python3 pay.py 41 0")
    run("sign_log", "curl localhost:8000/log")
    run("proto_form", "grep -A5 'message Order' kitchen.proto")
    run("grpc_line", "grep Cook order.py")
    run("grpc_run", "python3 order.py")


def main():
    restart(False)
    run("versions", "python3 --version; pip list 2>/dev/null | grep -E '^(fastapi|strawberry-graphql|grpcio|websockets|protobuf) '; curl --version | head -1 | cut -d' ' -f1-2; . /etc/os-release; echo $PRETTY_NAME")
    # REST
    run("rest_order", "curl -i localhost:8000/orders --json '{\"pizza\": 3}'")
    run("rest_get", "curl localhost:8000/orders/41")
    run("rest_404", "curl localhost:8000/pizzas/99")
    # one screen
    with sync_playwright() as p:
        for api in ("rest", "graphql"):
            r = [home(p, api) for _ in range(7)]
            seen, body = r[0][0], r[0][1]
            ms = round(statistics.median(x[2] for x in r))
            put(f"home_{api}", f"the app's home screen, api={api}, Chrome's Fast 4G setting, middle of 7 loads", "\n".join(seen) + f"\nrequests: {len(seen)}\nanswers: {body} bytes\ntime: {ms} ms", "first request sent to last answer received")
    run("gql_ask", "curl localhost:8000/graphql --json '{\"query\": \"{ user(id: 7) { firstName favorites { name price stars } } }\"}'")
    run("gql_typo", "curl -i localhost:8000/graphql --json '{\"query\": \"{ user(id: 7) { firstName favorites { nam } } }\"}'")
    # SOAP: the EU's own test service for company tax numbers
    run("soap_ask", "cat ask.xml")
    run("soap", "curl -s https://ec.europa.eu/taxation_customs/vies/services/checkVatTestService -H 'Content-Type: text/xml' -d @ask.xml | xmllint --format -", "the EU's public test service for VAT numbers: 100 always answers 'valid', with a made-up name")
    put("soap_size", "wc -c < ask.xml, and the letters of the two values we asked about (DE, 100)", f"envelope: {len((HERE / 'ask.xml').read_bytes())} bytes\nasked about: {len('DE100')} characters")
    # the webhook
    run("pay_poll", "python3 pay.py 41 8 & for i in $(seq 1 30); do s=$(curl -s localhost:8000/orders/41); echo \"$i  $s\"; case \"$s\" in *paid*) break;; esac; sleep 1; done", "the app asks 'paid yet?' once a second while the payment company needs 8 seconds")
    run("pay_log", "curl -s localhost:8000/log")
    run("fake_open", "curl localhost:8000/webhooks/payment -d '{\"order\": 99}'")
    run("fake_open_order", "curl localhost:8000/orders/99")
    restart(True)
    run("fake_signed", "curl localhost:8000/webhooks/payment -d '{\"order\": 99}'")
    run("fake_signed_order", "curl localhost:8000/orders/99")
    run("real_signed", "python3 pay.py 41 0; curl -s localhost:8000/log")
    # gRPC
    run("proto", "cat kitchen.proto")
    run("grpc_code", "cat order.py")
    run("grpc_call", "python3 order.py")
    run("grpc_size", "python3 size.py")
    run("grpc_curl", "curl localhost:50051")
    # the rider
    with sync_playwright() as p:
        for via in ("poll", "ws"):
            n, c, pb = track(p, via)
            put(f"track_{via}", f"the map open for 60 seconds, via={via}, bytes counted on the wire", json.dumps({**n, "bytes_up": c["up"], "bytes_down": c["down"], "bytes_total": c["up"] + c["down"], "page_html_bytes": pb, "connections": c["connections"]}))
    OUT.write_text(json.dumps(D, indent=1, ensure_ascii=False) + "\n")


typed()
if "typed" not in sys.argv: main()
OUT.write_text(json.dumps(D, indent=1, ensure_ascii=False) + "\n")
