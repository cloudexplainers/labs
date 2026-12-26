"""Films the shop's real screens while it runs (up.sh). Chromium runs on a virtual screen (:9) of 2560x1440, two device pixels to a page pixel; ffmpeg films it, and each
action's moment and box go to clips/<name>.track.json. python3 film.py [clip ...]"""
import hashlib, json, os, subprocess, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parents[1]
CLIPS, TMP = HERE / "clips", Path("/tmp/api-film")
CLIPS.mkdir(exist_ok=True); TMP.mkdir(exist_ok=True)
os.environ["DISPLAY"] = ":9"
RC = '<?xml version="1.0"?><openbox_config xmlns="http://openbox.org/3.4/rc"><applications><application class="*"><decor>no</decor></application></applications></openbox_config>'


def sh(c): return subprocess.run(["bash", "-c", c], capture_output=True, text=True).stdout.strip()


def screen():
    if not sh("pgrep -f 'Xvfb :9'"):
        subprocess.Popen(["Xvfb", ":9", "-screen", "0", "2560x1440x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
        (TMP / "rc.xml").write_text(RC)
        subprocess.Popen(["openbox", "--config-file", str(TMP / "rc.xml")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(0.5)


class Chrome:
    """A clean Chromium, optionally with its own Network panel docked on the right."""
    def __init__(self, url, tools=0):
        screen()
        prof = TMP / f"prof-{time.time_ns()}"
        (prof / "Default").mkdir(parents=True)
        dt = {"currentDockState": '"right"', "panel-selected-tab": '"network"', "panel-selectedTab": '"network"', "inspector-view.split-view-state": json.dumps({"vertical": {"size": tools}, "horizontal": {"size": 300}}),
              "InspectorView.splitViewState": json.dumps({"vertical": {"size": tools}, "horizontal": {"size": 300}}), "ui-theme": '"default"', "uiTheme": '"default"', "network-log-large-rows": "true", "networkLogLargeRows": "true",
              "network-show-overview": "false", "networkLogShowOverview": "false", "network-log.preserve-log": "false", "language": '"en-US"', "releaseNoteVersionSeen": "999", "release-note-version-seen": "999", "disable-self-xss-warning": "true"}
        (prof / "Default/Preferences").write_text(json.dumps({"devtools": {"preferences": dt, "synced_preferences_sync_disabled": dt}, "browser": {"has_seen_welcome_page": True}, "credentials_enable_service": False}))
        self.p = subprocess.Popen(["/opt/pw-browsers/chromium", f"--user-data-dir={prof}", "--no-sandbox", "--test-type", "--no-first-run", "--no-default-browser-check", "--force-device-scale-factor=2", "--window-size=1280,720", "--window-position=0,0",
                                   "--remote-debugging-port=9333", "--disable-infobars", "--lang=en-US", *(["--auto-open-devtools-for-tabs"] if tools else []), *([f"--proxy-server={os.environ['HTTPS_PROXY']}"] if url == "" else []), "about:blank"],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(4)
        self.pw = sync_playwright().start()
        self.b = self.pw.chromium.connect_over_cdp("http://127.0.0.1:9333")
        pages = [x for c in self.b.contexts for x in c.pages if not x.url.startswith("devtools")]
        self.pg = pages[0]
        if url: self.pg.goto(url)

    def close(self):
        self.b.close(); self.pw.stop(); self.p.terminate(); time.sleep(1)


class Film:
    def __init__(self, name):
        self.name, self.events, self.raw = name, [], TMP / f"{name}.raw.mp4"
        self.raw.unlink(missing_ok=True)
        self.f = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab", "-draw_mouse", "0", "-framerate", "30", "-video_size", "2560x1440", "-i", ":9", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", str(self.raw)], stdin=subprocess.PIPE)
        while not (self.raw.exists() and self.raw.stat().st_size): time.sleep(0.03)
        self.t0 = time.time()

    def mark(self, id_, box, do="mark"):
        x, y, w, h = box; t = round(time.time() - self.t0, 3)
        self.events.append({"id": id_, "do": do, "t": t, "end": t, "box": [round(v) for v in box], "x": x + w / 2, "y": y + h / 2, "around": []})

    def click(self, id_, box, wait=0.8):
        sh(f"xdotool mousemove {int((box[0] + box[2] / 2) * 2)} {int((box[1] + box[3] / 2) * 2)}"); time.sleep(0.35)
        self.mark(id_, box, "click"); sh("xdotool click 1"); time.sleep(wait)

    def type(self, id_, box, text, wait=0.4, delay=55, enter=False):
        sh(f"xdotool mousemove {int((box[0] + box[2] / 2) * 2)} {int((box[1] + box[3] / 2) * 2)} click 1"); time.sleep(0.3); sh("xdotool key ctrl+a")
        self.mark(id_, box, "type")
        subprocess.run(["xdotool", "type", "--delay", str(delay), text])
        self.events[-1]["end"] = round(time.time() - self.t0, 3)
        if enter: time.sleep(0.25); sh("xdotool key Return")
        time.sleep(wait)

    def done(self, note=""):
        self.f.communicate(b"q")
        dst, sheet = CLIPS / f"{self.name}.mp4", CLIPS / f"{self.name}.sheet.jpg"
        sh(f"ffmpeg -y -loglevel error -i {self.raw} -r 30 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -g 30 -movflags +faststart -an {dst} && ffmpeg -y -loglevel error -i {dst} -vf 'fps=1,scale=640:-1,tile=5x5' -frames:v 1 {sheet}")
        dur = float(sh(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {dst}"))
        (CLIPS / f"{self.name}.track.json").write_text(json.dumps({"version": 1, "clip": dst.name, "viewport": [1280, 720], "duration_s": round(dur, 3), "events": self.events}, indent=1) + "\n")
        reg = HERE / "clips.json"; d = json.loads(reg.read_text()) if reg.exists() else {"version": 1, "clips": []}
        d["clips"] = [c for c in d["clips"] if c["name"] != self.name] + [{"name": self.name, "file": f"clips/{dst.name}", "source_kind": "x11_walkthrough", "source": "the lab's own Chromium on a virtual screen", "width": 2560, "height": 1440, "fps": 30, "duration_s": round(dur, 3),
            "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(), "redacted_boxes": [], "inputs_pii_checked": True, "frames_reviewed": False, "contact_sheet": f"clips/{sheet.name}", "note": note, "track": f"clips/{self.name}.track.json", "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}]
        reg.write_text(json.dumps(d, indent=1) + "\n")
        print(self.name, round(dur, 1), [(e["id"], e["t"], e["box"]) for e in self.events], flush=True)


def shot(path): sh(f"import -window root {path}")


# ---------------------------------------------------------------- the clips
XHR, CLEAR, URL = [457, 170, 66, 18], [454, 120, 14, 14], [160, 48, 800, 30]
PP = [198, 98]          # Chrome's own Pretty-print box at our zoom


def box(pg, sel, dy=87):
    b = pg.locator(sel).first.bounding_box()
    return [b["x"] + 4, b["y"] + dy, b["width"], b["height"]]


def tidy(c):
    """Only the app's own requests in the list, and an empty list to start with."""
    for b in (XHR, CLEAR): sh(f"xdotool mousemove {int((b[0] + b[2] / 2) * 2)} {int((b[1] + b[3] / 2) * 2)} click 1"); time.sleep(0.4)


def slow():
    """Fast 4G, picked in the Network panel's own menu, so the recording shows the setting."""
    for x, y in ((803, 128), (788, 214)): sh(f"xdotool mousemove {x * 2} {y * 2} click 1"); time.sleep(0.8)


def order():
    """The app being used: the home screen loads, one pizza, one order; its requests line up beside it."""
    c = Chrome("http://localhost:8000/app?api=rest", 860); time.sleep(1.5); tidy(c)
    f = Film("order"); time.sleep(0.8)
    f.click("reload", [92, 56, 14, 14], 1.8)
    f.click("pizza", box(c.pg, ".p"), 1.3)
    f.click("tap", box(c.pg, "#order"), 1.2)
    f.mark("done", box(c.pg, "#n")); time.sleep(0.4)
    f.mark("row", [420, 560, 856, 41]); time.sleep(2.2)
    shot("/tmp/api-film/order.png"); f.done(); c.close()


def home():
    """The same screen loaded twice on Chrome's Fast 4G setting: from the REST side, then from GraphQL."""
    c = Chrome("http://localhost:8000/app?api=rest", 860); time.sleep(1.5); slow(); tidy(c)
    f = Film("home"); time.sleep(0.8)
    f.click("reload", [92, 56, 14, 14], 2.2)
    f.mark("rows", [420, 304, 856, 330]); shot("/tmp/api-film/home1.png"); time.sleep(2.5)
    f.type("gql", URL, "localhost:8000/app?api=graphql", 2.2, 40, True)
    f.mark("one", [420, 304, 856, 42]); shot("/tmp/api-film/home2.png"); time.sleep(2.5)
    f.done("Fast 4G is Chrome's own network setting"); c.close()


def track():
    """The map asking once a second, then the same map on one open line, with a message going back up it."""
    c = Chrome("http://localhost:8000/app?api=rest", 860); time.sleep(1.5)
    c.pg.goto("http://localhost:8000/track?via=poll&order=801"); time.sleep(0.6); tidy(c)
    f = Film("poll"); time.sleep(16); f.mark("end", [420, 304, 856, 330]); shot("/tmp/api-film/poll.png"); time.sleep(1); f.done(); c.close()


def live():
    c = Chrome("http://localhost:8000/app?api=rest", 860); time.sleep(1.2)
    c.pg.goto(f"http://localhost:8000/track?via=ws&order={int(time.time())}"); time.sleep(1); tidy_sock = [817, 170, 46, 18]
    sh(f"xdotool mousemove {int((tidy_sock[0] + 23) * 2)} {int(179 * 2)} click 1"); time.sleep(0.5)
    f = Film("live"); time.sleep(0.8)
    f.mark("one", [420, 304, 856, 42]); shot("/tmp/api-film/live0.png"); time.sleep(0.8)
    f.click("open", [440, 310, 120, 30], 0.9)
    f.click("messages", [728, 281, 60, 20], 2.6)
    f.mark("list", [610, 330, 660, 130]); time.sleep(3)
    f.type("write", box(c.pg, "#m"), "Leave it at the door", 0.4)
    f.click("send", box(c.pg, "#go"), 2.2)
    f.mark("reply", box(c.pg, "#says")); time.sleep(1); shot("/tmp/api-film/live1.png"); time.sleep(2)
    f.done(); c.close()


def lines():
    """The same answer on an SSE line and a WebSocket line; the server is killed and started again."""
    c = Chrome("http://localhost:8000/lines"); sh("xdotool mousemove 1280 1300 click 1"); f = Film("lines"); c.pg.reload(); f.mark("start", [30, 120, 580, 560]); time.sleep(4.2)
    subprocess.run(["bash", "-c", "kill -9 $(cat /tmp/api-lab/stream.pid)"]); f.mark("plug", [30, 120, 580, 80]); time.sleep(1.5)
    f.mark("dead", [660, 120, 580, 80]); time.sleep(1.5)
    env = {**os.environ, "PYTHONPATH": "/tmp/api-lab", "PYTHONDONTWRITEBYTECODE": "1"}
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "stream:app", "--port", "8001", "--log-level", "warning"], cwd=HERE / "lab", env=env, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    Path("/tmp/api-lab/stream.pid").write_text(str(p.pid)); f.mark("back", [30, 120, 580, 80])
    c.pg.wait_for_function("document.getElementById('sa').textContent === 'finished'", timeout=30000)
    f.mark("finished", [30, 120, 580, 560]); time.sleep(2); shot("/tmp/api-film/lines.png")
    print("SSE:", c.pg.inner_text("#ta"), "\nWS:", c.pg.inner_text("#tb"), c.pg.inner_text("#sb")); f.done(); c.close()


PRETTY = """(names) => { const pre = [...document.querySelectorAll('pre')].filter(p => p.offsetHeight)[0], n = pre.firstChild, t = n.data, r = document.createRange();
  const at = (k) => { const a = t.indexOf(k), e = t.indexOf('\\n', a); r.setStart(n, a); r.setEnd(n, e); const b = r.getBoundingClientRect(); return [b.x, b.y, b.right, b.bottom]; };
  const q = names.map(at); return [Math.min(...q.map(b => b[0])), Math.min(...q.map(b => b[1])), Math.max(...q.map(b => b[2])), Math.max(...q.map(b => b[3]))]; }"""


def met():
    """A real public REST API in a browser: one painting has one address, change the number and it is another painting. Chrome's own Pretty-print puts one field on each line."""
    U = "https://collectionapi.metmuseum.org/public/collection/v1/objects/"
    c = Chrome(""); IMG = "https://images2.metmuseum.org/CRDImages/ep/web-large/DP-42549-001.jpg"
    for u, n in ((U + "436121", 4), (IMG, 3)):          # the browser's own zoom, so that the text can be read
        c.pg.goto(u); time.sleep(1); sh("xdotool mousemove 1280 1300 click 1"); [sh("xdotool key ctrl+plus") for _ in range(n)]; time.sleep(0.5)
    Z = lambda: c.pg.evaluate("window.outerWidth / window.innerWidth")

    def spot(*names):
        z, (a, b, d, e) = Z(), c.pg.evaluate(PRETTY, list(names)); return [a * z - 4, b * z + 87 - 3, (d - a) * z + 8, (e - b) * z + 6]

    def go(y, wait=0.8):
        c.pg.evaluate("(y) => window.scrollTo({top: y, behavior: 'smooth'})", y); time.sleep(wait)
    c.pg.goto(U + "436121"); time.sleep(0.6); BOX = [PP[0], PP[1], 14, 14]
    c.pg.goto("about:blank"); time.sleep(0.5); f = Film("met"); time.sleep(0.6)
    f.type("ask", URL, U[8:] + "436535", 1.6, 30, True); f.mark("json", [10, 90, 1260, 300]); time.sleep(0.6)
    f.click("pretty", BOX, 0.9); shot("/tmp/api-film/met1.png"); f.mark("pair", spot('"objectID"')); time.sleep(1)
    top = c.pg.evaluate("(k) => { const pre = [...document.querySelectorAll('pre')].filter(p => p.offsetHeight)[0], n = pre.firstChild, r = document.createRange(), a = n.data.indexOf(k); r.setStart(n, a); r.setEnd(n, a + 3); return r.getBoundingClientRect().y + scrollY; }", '"title"')
    go(top - 130 / Z()); f.mark("who", spot('"title"', '"artistDisplayName"')); shot("/tmp/api-film/met2.png"); time.sleep(1.2)
    go(0); f.mark("pic", spot('"primaryImageSmall"')); time.sleep(0.8)
    f.type("image", URL, IMG, 2.2, 14, True); shot("/tmp/api-film/met3.png")
    f.type("other", URL, U[8:] + "436121", 1.2, 20, True)
    f.click("pretty2", BOX, 0.5); go(top - 230 / Z(), 0.7); f.mark("another", spot('"title"')); shot("/tmp/api-film/met4.png"); time.sleep(2)
    f.done(); c.close()


for w in sys.argv[1:]:
    globals()[w.replace("-", "_")]()
