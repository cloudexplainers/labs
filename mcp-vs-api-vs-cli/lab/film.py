"""Films the shop's API in a real browser while shop.py runs on port 8100. Chromium runs on a virtual screen (:9) of 2560x1440, two device pixels to a page pixel; ffmpeg films it, and each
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


PRETTY = """(names) => { const pre = [...document.querySelectorAll('pre')].filter(p => p.offsetHeight)[0], n = pre.firstChild, t = n.data, r = document.createRange();
  const at = (k) => { const a = t.indexOf(k), e = t.indexOf('\\n', a); r.setStart(n, a); r.setEnd(n, e); const b = r.getBoundingClientRect(); return [b.x, b.y, b.right, b.bottom]; };
  const q = names.map(at); return [Math.min(...q.map(b => b[0])), Math.min(...q.map(b => b[1])), Math.max(...q.map(b => b[2])), Math.max(...q.map(b => b[3]))]; }"""


def ask():
    """The shop's API in a browser: one address, one order; one letter wrong, and nothing; another number, another order."""
    c = Chrome("http://localhost:8100/orders/1000"); time.sleep(0.5); sh("xdotool mousemove 1280 1300 click 1"); [sh("xdotool key ctrl+plus") for _ in range(5)]; time.sleep(0.6)
    Z = lambda: c.pg.evaluate("window.outerWidth / window.innerWidth")

    def spot(*names):
        z, (a, b, d, e) = Z(), c.pg.evaluate(PRETTY, list(names)); return [a * z - 6, b * z + 87 - 3, (d - a) * z + 12, (e - b) * z + 6]
    c.pg.goto("about:blank"); time.sleep(0.5); f = Film("ask"); time.sleep(0.6); BOX = [PP[0], PP[1], 14, 14]
    f.type("ask", URL, "localhost:8100/orders/1047", 1.4, 45, True); f.mark("json", [10, 90, 1260, 200]); time.sleep(0.4); shot("/tmp/api-film/a0.png")
    f.click("pretty", BOX, 0.9); shot("/tmp/api-film/a1.png"); f.mark("who", spot('"customer"')); time.sleep(0.6); f.mark("what", spot('"item"', '"quantity"')); time.sleep(2)
    f.type("wrong", URL, "localhost:8100/order/1047", 1.2, 45, True); f.mark("nope", [10, 90, 700, 60]); time.sleep(2); shot("/tmp/api-film/a2.png")
    f.done("the practice shop's own API"); c.close()


for w in sys.argv[1:]:
    globals()[w.replace("-", "_")]()
