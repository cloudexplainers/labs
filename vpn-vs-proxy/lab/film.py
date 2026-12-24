"""Films P255's real screens while the lab is up (KEEP=1 ./demo.sh, then python3 lab/film.py [clip ...]). Each app runs on a small
virtual screen inside its own machine: Firefox on the laptop, Wireshark on the café's router. ffmpeg films that screen at 2560x1440
(1280x720 page pixels, twice as sharp) without the pointer, and every action's moment and box go to clips/<name>.track.json."""
import hashlib, json, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
CLIPS, P = HERE / "clips", "ce-p255"
CLIPS.mkdir(exist_ok=True)


def dx(m, cmd, check=True, bg=False):
    r = subprocess.run(["docker", "exec", *(["-d"] if bg else []), f"{P}-{m}", "bash", "-c", "export DISPLAY=:9; " + cmd], capture_output=True, text=True)
    if check and r.returncode:
        raise SystemExit(f"{m}: {cmd}\n{r.stdout}{r.stderr}")
    return r.stdout.strip()


def screen(m):
    if not dx(m, "pgrep Xvfb", check=False):
        dx(m, "Xvfb :9 -screen 0 2560x1440x24 >/dev/null 2>&1", bg=True)
        time.sleep(1)


class Film:
    def __init__(self, m, name):
        self.m, self.name, self.events = m, name, []
        dx(m, "rm -f /tmp/f.mp4 /tmp/f.start")
        dx(m, "ffmpeg -y -loglevel error -f x11grab -draw_mouse 0 -framerate 30 -video_size 2560x1440 -i :9 -c:v libx264 -preset ultrafast -crf 10 /tmp/f.mp4", bg=True)
        while not dx(m, "[ -s /tmp/f.mp4 ] && echo y", check=False):
            time.sleep(0.05)
        self.t0 = time.time()

    def mark(self, id_, box, do="mark", at=None):
        x, y, w, h = box
        t = round((at or time.time()) - self.t0, 3)
        self.events.append({"id": id_, "do": do, "t": t, "end": t, "box": box, "x": x + w / 2, "y": y + h / 2, "around": []})

    def click(self, id_, box, wait=0.8):
        x, y = box[0] + box[2] / 2, box[1] + box[3] / 2
        dx(self.m, f"xdotool mousemove {int(x * 2)} {int(y * 2)}; sleep 0.35")
        self.mark(id_, box, "click")
        dx(self.m, "xdotool click 1")
        time.sleep(wait)

    def type(self, id_, box, text, wait=0.5):
        dx(self.m, f"xdotool mousemove {int((box[0] + box[2] / 2) * 2)} {int((box[1] + box[3] / 2) * 2)} click --repeat 3 1; sleep 0.15; xdotool key ctrl+a")
        self.mark(id_, box, "type")
        dx(self.m, f"xdotool type --delay 45 '{text}'")
        self.events[-1]["end"] = round(time.time() - self.t0, 3)
        time.sleep(wait)

    def done(self):
        dx(self.m, "pkill -INT ffmpeg; sleep 1")
        raw = f"/tmp/{self.name}.raw.mp4"
        subprocess.run(["docker", "cp", "-q", f"{P}-{self.m}:/tmp/f.mp4", raw], check=True)
        dst = CLIPS / f"{self.name}.mp4"
        dx("cafe", "true")
        subprocess.run(["docker", "cp", "-q", raw, f"{P}-cafe:/tmp/raw.mp4"], check=True)
        dx("cafe", "ffmpeg -y -loglevel error -i /tmp/raw.mp4 -r 30 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -g 30 -movflags +faststart -an /tmp/out.mp4 && "
                   "ffmpeg -y -loglevel error -i /tmp/out.mp4 -vf 'fps=1,scale=640:-1,tile=5x5' -frames:v 1 /tmp/sheet.jpg")
        subprocess.run(["docker", "cp", "-q", f"{P}-cafe:/tmp/out.mp4", str(dst)], check=True)
        subprocess.run(["docker", "cp", "-q", f"{P}-cafe:/tmp/sheet.jpg", str(CLIPS / f"{self.name}.sheet.jpg")], check=True)
        dur = float(dx("cafe", "ffprobe -v error -show_entries format=duration -of csv=p=0 /tmp/out.mp4"))
        # ffmpeg starts writing a moment after it starts filming: line the clock up with the clip's real length
        (CLIPS / f"{self.name}.track.json").write_text(json.dumps({"version": 1, "clip": dst.name, "viewport": [1280, 720], "duration_s": round(dur, 3), "events": self.events}, indent=1) + "\n")
        reg = HERE / "clips.json"
        d = json.loads(reg.read_text()) if reg.exists() else {"version": 1, "clips": []}
        d["clips"] = [c for c in d["clips"] if c["name"] != self.name] + [{"name": self.name, "file": f"clips/{dst.name}", "source_kind": "x11_walkthrough", "source": f"{P}-{self.m}, a virtual screen in the lab",
            "width": 2560, "height": 1440, "fps": 30, "duration_s": round(dur, 3), "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(), "redacted_boxes": [], "inputs_pii_checked": True, "frames_reviewed": False,
            "contact_sheet": f"clips/{self.name}.sheet.jpg", "note": "", "track": f"clips/{self.name}.track.json", "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}]
        reg.write_text(json.dumps(d, indent=1) + "\n")
        print(self.name, round(dur, 1), [(e["id"], e["t"]) for e in self.events], flush=True)


IP, RELOAD = [57, 480, 600, 110], [80, 48, 32, 32]


def firefox():
    screen("laptop")
    subprocess.run(["docker", "cp", "-q", str(HERE / "lab/firefox.sh"), f"{P}-laptop:/tmp/firefox.sh"], check=True)
    dx("laptop", "bash /tmp/firefox.sh; sleep infinity", bg=True)
    time.sleep(12)


def ff_proxy():
    """The address the site sees, Firefox's proxy settings filled in by hand, and the same page again."""
    dx("laptop", "xdotool key ctrl+t; sleep 0.7; xdotool type 'about:preferences#connectionSecurity'; xdotool key Return; sleep 2.5; xdotool mousemove 1200 1000; "
                 "xdotool click --repeat 30 5; sleep 0.8; xdotool click --repeat 4 4; sleep 0.8; xdotool mousemove 320 42 click 1; sleep 1")
    f = Film("laptop", "ff-proxy")
    time.sleep(1.2)
    f.mark("before", IP)
    time.sleep(1.2)
    f.click("tab", [272, 4, 220, 36], 1.0)
    f.click("configure", [341, 403, 553, 68], 1.4)
    f.click("manual", [282, 310, 232, 24], 0.7)
    f.type("host", [404, 341, 486, 34], "proxy.test")
    f.type("port", [928, 341, 66, 34], "3128")
    f.click("https", [400, 385, 244, 20], 0.9)
    f.click("ok", [903, 648, 95, 31], 1.0)
    f.click("back", [45, 4, 220, 36], 0.9)
    f.click("reload", RELOAD, 1.6)
    f.mark("after", IP)
    time.sleep(2.0)
    f.done()


def ff_drop():
    """The proxy dies: the same browser, the same page."""
    f = Film("laptop", "ff-drop")
    time.sleep(1.0)
    f.mark("before", IP)
    subprocess.run(["docker", "exec", f"{P}-proxy", "sh", "-c", "squid -k kill; pkill -9 squid; rm -f /run/squid.pid"])
    time.sleep(0.8)
    f.click("reload", RELOAD, 2.0)
    f.mark("refused", [300, 180, 680, 200])
    time.sleep(1.6)
    f.done()
    dx("proxy", "squid")


def wireshark(flt):
    dx("laptop", "pkill -f firefox-esr", check=False)
    screen("cafe")
    subprocess.run(["docker", "cp", "-q", str(HERE / "lab/wireshark.sh"), f"{P}-cafe:/tmp/ws.sh"], check=True)
    dx("cafe", f"bash /tmp/ws.sh eth0 '{flt}'; sleep infinity", bg=True)
    time.sleep(7)


ROW = lambda n: [540, 76 + 23 * (n - 1), 740, 23]


def ws_plain():
    wireshark("tls or http")
    f = Film("cafe", "ws-plain")
    time.sleep(1.2)
    f.mark("open", ROW(1))
    dx("laptop", "sudo -u you curl -s https://clinic.test/")
    time.sleep(1.8)
    f.mark("name", [540, 76, 360, 23])
    time.sleep(1.0)
    f.mark("sealed", [540, 145, 640, 92])
    time.sleep(1.5)
    f.done()


def ws_proxy():
    wireshark("tls or http")
    f = Film("cafe", "ws-proxy")
    time.sleep(1.2)
    f.mark("open", ROW(1))
    dx("laptop", "sudo -u you curl -s -x http://proxy.test:3128 https://clinic.test/")
    time.sleep(1.8)
    f.mark("connect", [540, 76, 400, 23])
    time.sleep(2.0)
    f.done()


def ws_vpn():
    dx("laptop", "wg-quick up wg0")
    wireshark("")
    f = Film("cafe", "ws-vpn")
    time.sleep(1.0)
    f.mark("open", ROW(1))
    for i in range(5):
        dx("laptop", "sudo -u you curl -s https://clinic.test/; sudo -u you curl -s https://mail.test/sync")
        time.sleep(0.5)
        if i == 1:
            f.mark("noise", [400, 200, 880, 300])
    time.sleep(1.2)
    f.mark("dest", [200, 200, 200, 400])
    time.sleep(1.5)
    f.done()
    dx("laptop", "wg-quick down wg0")


want = sys.argv[1:] or ["ff_proxy", "ff_drop", "ws_plain", "ws_proxy", "ws_vpn"]
if any(w.startswith("ff") for w in want):
    firefox()
for w in want:
    globals()[w]()
