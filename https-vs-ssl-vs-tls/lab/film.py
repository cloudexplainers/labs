"""Films P272's real screens while the lab is up (lab/up.sh, then lab/visit.sh on the laptop, then python3 lab/film.py [clip ...]). Each app runs on a
virtual screen inside the lab's laptop. ffmpeg films it at 2560x1440 (1280x720 page pixels, twice as sharp) without the pointer, and every action's
moment and box go to clips/<name>.track.json. From vpn-vs-proxy/lab/film.py."""
import hashlib, json, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
CLIPS, M = HERE / "clips", "ce-p272-laptop"
CLIPS.mkdir(exist_ok=True)


def dx(cmd, check=True, bg=False):
    r = subprocess.run(["docker", "exec", *(["-d"] if bg else []), M, "bash", "-c", "export DISPLAY=:9; " + cmd], capture_output=True, text=True)
    if check and r.returncode:
        raise SystemExit(f"{cmd}\n{r.stdout}{r.stderr}")
    return r.stdout.strip()


def cp(a, b):
    subprocess.run(["docker", "cp", "-q", str(a), str(b)], check=True)


class Film:
    def __init__(self, name):
        self.name, self.events, self.tmp = name, [], f"/tmp/{name}-{int(time.time())}"
        dx(f"ffmpeg -y -loglevel error -f x11grab -draw_mouse 0 -framerate 30 -video_size 2560x1440 -i :9 -c:v libx264 -preset ultrafast -crf 10 {self.tmp}.raw.mp4", bg=True)
        while not dx(f"[ -s {self.tmp}.raw.mp4 ] && echo y", check=False):
            time.sleep(0.05)
        self.t0 = time.time()

    def mark(self, id_, box, do="mark"):
        x, y, w, h = box
        t = round(time.time() - self.t0, 3)
        self.events.append({"id": id_, "do": do, "t": t, "end": t, "box": box, "x": x + w / 2, "y": y + h / 2, "around": []})

    def click(self, id_, box, wait=0.8):
        dx(f"xdotool mousemove {int((box[0] + box[2] / 2) * 2)} {int((box[1] + box[3] / 2) * 2)}; sleep 0.35")
        self.mark(id_, box, "click")
        dx("xdotool click 1")
        time.sleep(wait)

    def type(self, id_, box, text, wait=0.9, key=""):
        dx(f"xdotool mousemove {int((box[0] + box[2] / 2) * 2)} {int((box[1] + box[3] / 2) * 2)} click --repeat 3 1; sleep 0.15; xdotool key ctrl+a")
        self.mark(id_, box, "type")
        dx(f"xdotool type --delay 70 '{text}'" + (f"; sleep .3; xdotool key {key}" if key else ""))
        self.events[-1]["end"] = round(time.time() - self.t0, 3)
        time.sleep(wait)

    def done(self):
        dx("pkill -INT ffmpeg; sleep 1")
        dst, t = CLIPS / f"{self.name}.mp4", self.tmp
        dx(f"ffmpeg -y -loglevel error -i {t}.raw.mp4 -r 30 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -g 30 -movflags +faststart -an {t}.mp4 && "
           f"ffmpeg -y -loglevel error -i {t}.mp4 -vf 'fps=1,scale=640:-1,tile=4x4' -frames:v 1 {t}.jpg")
        cp(f"{M}:{t}.mp4", dst); cp(f"{M}:{t}.jpg", CLIPS / f"{self.name}.sheet.jpg")
        dur = round(float(dx(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {t}.mp4")), 3)
        (CLIPS / f"{self.name}.track.json").write_text(json.dumps({"version": 1, "clip": dst.name, "viewport": [1280, 720], "duration_s": dur, "events": self.events}, indent=1) + "\n")
        reg = HERE / "clips.json"
        d = json.loads(reg.read_text()) if reg.exists() else {"version": 1, "clips": []}
        d["clips"] = [c for c in d["clips"] if c["name"] != self.name] + [{"name": self.name, "file": f"clips/{dst.name}", "source_kind": "x11_walkthrough", "source": f"{M}, a virtual screen in the lab",
            "width": 2560, "height": 1440, "fps": 30, "duration_s": dur, "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(), "redacted_boxes": [], "inputs_pii_checked": True, "frames_reviewed": False,
            "contact_sheet": f"clips/{self.name}.sheet.jpg", "note": "", "track": f"clips/{self.name}.track.json", "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}]
        reg.write_text(json.dumps(d, indent=1) + "\n")
        print(self.name, dur, [(e["id"], e["t"]) for e in self.events], flush=True)


FILTER = [20, 24, 260, 17]                                                  # only its left end: that is where the words are
ROW = lambda n: [0, 75 + 22.9 * (n - 1), 1230, 23]                           # the packet list
SPLIT = 130                                                                    # where the packet list ends and the chosen packet's layers begin
L = lambda n, x=8, w=330: [x, SPLIT + 4 + 22.9 * (n - 1), w, 23]               # the layers of the chosen packet


def wireshark(flt="", tree=False, keys=False, cap="/tmp/clean.pcap"):
    cp(HERE / "lab/wireshark.sh", f"{M}:/tmp/wireshark.sh")
    dx("[ -f /tmp/clean.pcap ] || tshark -r /tmp/visit.pcap -Y 'not arp' -w /tmp/clean.pcap 2>/dev/null", check=False)
    dx(f"bash /tmp/wireshark.sh {cap} '{flt}' {'tree' if tree else 'x'} '{'/tmp/visit.keys' if keys else ''}'; sleep infinity", bg=True)
    time.sleep(7)
    if tree:
        dx(f"xdotool mousemove 1200 764 mousedown 1; sleep .2; xdotool mousemove 1200 500; sleep .1; xdotool mousemove 1200 {SPLIT * 2 + 2}; sleep .2; xdotool mouseup 1; sleep .3; xdotool mousemove 600 172 click 1; sleep .5")


def ws_three():
    """Wireshark is asked for each of the three names."""
    wireshark()
    f = Film("ws-three")
    time.sleep(1.0)
    f.type("https", FILTER, "https", 1.5)
    f.type("ssl", FILTER, "ssl", 1.5)
    f.type("tls", FILTER, "tls", 1.6, "Return")
    f.mark("rows", [0, 75, 1230, 300])
    time.sleep(1.5)
    f.done()


def ws_plain():
    """The sign-in over HTTP: one click opens the form."""
    wireshark("http.request && urlencoded-form", tree=True, cap="/tmp/shop.pcap")
    f = Film("ws-plain")
    time.sleep(1.2)
    f.mark("packet", ROW(1))
    time.sleep(0.8)
    f.click("form", L(6, 4, 14), 0.8)
    f.mark("password", L(8, 20, 480))
    time.sleep(1.8)
    f.done()


def ws_sealed():
    """The same sign-in over HTTPS, as anyone else on the wire has it."""
    wireshark("tls.app_data && ip.dst==203.0.113.80 && tcp.len==200", tree=True)
    f = Film("ws-sealed")
    time.sleep(1.2)
    f.mark("packet", ROW(1))
    time.sleep(0.6)
    f.click("tls", L(5, 4, 14), 0.7)
    f.click("record", L(6, 24, 14), 0.8)
    f.mark("sealed", L(10, 60, 700))
    time.sleep(1.8)
    f.done()


def ws_inside():
    """The same packet again, on the machine that has the key."""
    wireshark("http.request.method==POST && tls", tree=True, keys=True)
    f = Film("ws-inside")
    time.sleep(1.2)
    f.mark("tls", L(5))
    time.sleep(0.8)
    f.mark("http", L(6))
    time.sleep(0.8)
    f.click("form", L(7, 4, 14), 0.8)
    f.mark("password", L(9, 20, 480))
    time.sleep(1.8)
    f.done()


def ws_number():
    """The hello that names TLS 1.0, opened down to the number it sends."""
    wireshark("tls.handshake.type==1 && tls.handshake.version==0x0301", tree=True)
    f = Film("ws-number")
    time.sleep(1.2)
    f.mark("packet", ROW(1))
    time.sleep(0.6)
    f.click("tls", L(5, 4, 14), 0.7)
    f.click("record", L(6, 24, 14), 0.7)
    f.click("hello", L(10, 44, 14), 0.8)
    f.mark("version", L(13, 60, 420))
    time.sleep(1.8)
    f.done()


URL = [200, 50, 740, 26]


def chrome(url):
    cp(HERE / "lab/chrome.sh", f"{M}:/tmp/chrome.sh")
    dx(f"bash /tmp/chrome.sh {url}", bg=True)
    time.sleep(5)
    dx("xdotool mousemove 1500 1300")


def ch_signin():
    """Signing in to the shop over plain HTTP."""
    chrome("http://leafy.test/")
    dx("tcpdump -i eth0 -Z root -U -w /tmp/shop.pcap port 80", bg=True)                # ws_plain opens this very sign-in
    f = Film("ch-signin")
    time.sleep(0.8)
    f.type("name", [831, 337, 363, 53], "sam", 0.4)
    f.type("password", [831, 436, 363, 53], "monstera-42", 0.5)
    f.click("signin", [831, 504, 363, 57], 1.8)
    f.done()
    dx("pkill tcpdump; sleep .5; chmod 644 /tmp/shop.pcap", check=False)


def ch_refused():
    """Chrome meets a server that speaks nothing but SSL 3.0."""
    chrome("https://leafy.test/")
    f = Film("ch-refused")
    time.sleep(1.0)
    f.type("address", URL, "https://old.leafy.test", 1.4, "Return")
    f.mark("refused", [338, 285, 520, 60])
    time.sleep(1.0)
    f.mark("code", [338, 375, 270, 18])
    time.sleep(1.8)
    f.done()


def ch_check():
    """F12, then the Security panel."""
    chrome("https://leafy.test/")
    f = Film("ch-check")
    time.sleep(1.0)
    f.mark("f12", [200, 84, 880, 600])
    dx("xdotool key F12")
    time.sleep(2.0)
    f.click("more", [1063, 90, 20, 20], 0.9)
    f.click("security", [1060, 205, 110, 22], 1.4)
    f.mark("valid", [820, 180, 440, 260])
    time.sleep(2.0)
    f.done()


def tb_mail():
    """The connection security menu in a mail app."""
    cp(HERE / "lab/mail.sh", f"{M}:/tmp/mail.sh")
    dx("bash /tmp/mail.sh", bg=True)
    time.sleep(13)
    dx("xdotool mousemove 2501 1344 click 1; sleep .5; xdotool mousemove 2360 146 click 1; sleep 2; xdotool mousemove 307 347 click 1; sleep 1.5")
    f = Film("tb-mail")
    time.sleep(1.2)
    f.click("menu", [518, 323, 100, 31], 1.6)
    f.mark("options", [518, 355, 100, 80])
    time.sleep(1.0)
    f.click("ssltls", [533, 411, 80, 20], 1.0)
    f.mark("port", [848, 184, 136, 30])
    time.sleep(0.8)
    f.click("test", [524, 356, 168, 18], 2.6)
    f.done()


if __name__ == "__main__":
    for w in sys.argv[1:] or [k for k, v in list(globals().items()) if k.startswith(("ws_", "ch_", "tb_"))]:
        globals()[w]()
