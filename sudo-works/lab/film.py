"""Films two real terminals one above the other while the lab runs (up.sh). Xterms on a virtual screen (:9) of 2560x1440, filmed by ffmpeg; every typed command's moment and box go
to clips/<name>.track.json. python3 film.py [clip ...]"""
import hashlib, json, os, subprocess, sys, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parents[1]
CLIPS, TMP = HERE / "clips", Path("/tmp/sudo-film")
CLIPS.mkdir(exist_ok=True); TMP.mkdir(exist_ok=True)
os.environ["DISPLAY"] = ":9"
JB = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"
PW = {"you": "tulips-42", "dave": "cactus-7"}


def sh(c): return subprocess.run(["bash", "-c", c], capture_output=True, text=True).stdout.strip()


def screen():
    if not sh("pgrep -f 'Xvfb :9'"):
        subprocess.Popen(["Xvfb", ":9", "-screen", "0", "2560x1440x24", "-noreset"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5)


class Desk:
    """Windows drawn on the background, with a borderless terminal inside each. wins: [(title, machine, user)]; boxes in 1280x720 page pixels."""
    def __init__(self, wins, size=50):
        screen(); sh(f"rm -f {TMP}/t*.log; pkill xterm; docker exec debian pkill -x sudo; docker exec ubuntu pkill -x sudo"); time.sleep(0.3)
        im = Image.new("RGB", (2560, 1440), "#141a33"); d = ImageDraw.Draw(im); f = ImageFont.truetype(JB, 34); n = len(wins); self.box = []
        gap, w, h = 36, 2560 - 72, (1440 - 36 * (n + 1)) // n
        for i, (title, *_r) in enumerate(wins):
            x, y = gap, gap + i * (h + gap)
            d.rounded_rectangle([x, y, x + w, y + h], 26, fill="#0b0f20", outline="#4b5a94", width=4); d.rounded_rectangle([x + 4, y + 4, x + w - 4, y + 84], 24, fill="#27315a"); d.rectangle([x + 4, y + 50, x + w - 4, y + 84], fill="#27315a")
            d.text((x + 34, y + 20), title, font=f, fill="#dfe6ff"); self.box.append((x + 30, y + 100, w - 60, h - 116))
        im.save(TMP / "bg.png"); sh(f"feh --bg-center {TMP}/bg.png"); time.sleep(1); self.ids = []
        for i, (title, box, user) in enumerate(wins):
            x, y, w_, h_ = self.box[i]
            subprocess.Popen(["xterm", "-name", f"t{i}", "-fa", "JetBrains Mono:bold", "-fs", str(size), "-bg", "#0b0f20", "-fg", "#e8edff", "-cr", "#ffc53d", "-b", "0", "-l", "-lf", str(TMP / f"t{i}.log"), "-bw", "0", "+sb", "-geometry", f"+{x}+{y}", "-xrm", "*metaSendsEscape: true",
                              "-e", "docker", "exec", "-it", "-e", "LANG=C.UTF-8", "-e", "TERM=xterm-256color", "-u", user, "-w", f"/home/{user}", box, "bash"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(1.2); wid = sh(f"xdotool search --classname t{i} | tail -1"); sh(f"xdotool windowmove {wid} {x} {y} windowsize {wid} {w_} {h_}"); self.ids.append(wid)
        time.sleep(0.8)

    def close(self): sh("pkill xterm")


class Film:
    def __init__(self, name, desk):
        self.name, self.events, self.raw, self.d = name, [], TMP / f"{name}.raw.mp4", desk
        self.raw.unlink(missing_ok=True)
        self.f = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab", "-draw_mouse", "0", "-framerate", "30", "-video_size", "2560x1440", "-i", ":9", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", str(self.raw)], stdin=subprocess.PIPE)
        while not (self.raw.exists() and self.raw.stat().st_size): time.sleep(0.03)
        self.t0 = time.time()

    def t(self): return round(time.time() - self.t0, 3)

    def mark(self, id_, win=0, box=None, do="mark"):
        x, y, w, h = [v / 2 for v in self.d.box[win]] if box is None else box
        self.events.append({"id": id_, "do": do, "t": self.t(), "end": self.t(), "box": [round(x), round(y), round(w), round(h)], "x": x + w / 2, "y": y + h / 2, "around": []})

    def type(self, id_, win, text, enter=True, wait=0.6, delay=60, box=None):
        sh(f"xdotool windowfocus {self.d.ids[win]}"); time.sleep(0.15); self.mark(id_, win, box, "type")
        subprocess.run(["xdotool", "type", "--delay", str(delay), text]); self.events[-1]["end"] = self.t()
        if enter: time.sleep(0.3); sh("xdotool key Return")
        time.sleep(wait)

    def done(self, note=""):
        self.f.communicate(b"q")
        dst, sheet = CLIPS / f"{self.name}.mp4", CLIPS / f"{self.name}.sheet.jpg"
        sh(f"ffmpeg -y -loglevel error -i {self.raw} -r 30 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -g 30 -movflags +faststart -an {dst} && ffmpeg -y -loglevel error -i {dst} -vf 'fps=1,scale=640:-1,tile=4x5' -frames:v 1 {sheet}")
        register(self.name, dst, sheet, self.events, "two real terminals of the lab on a virtual screen", note)


def register(name, dst, sheet, events, source, note="", size=(2560, 1440)):
    dur = float(sh(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {dst}"))
    (CLIPS / f"{name}.track.json").write_text(json.dumps({"version": 1, "clip": dst.name, "viewport": [1280, 720], "duration_s": round(dur, 3), "events": events}, indent=1) + "\n")
    reg = HERE / "clips.json"; d = json.loads(reg.read_text()) if reg.exists() else {"version": 1, "clips": []}
    d["clips"] = [c for c in d["clips"] if c["name"] != name] + [{"name": name, "file": f"clips/{dst.name}", "source_kind": "x11_walkthrough", "source": source, "width": size[0], "height": size[1], "fps": 30, "duration_s": round(dur, 3),
        "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(), "redacted_boxes": [], "inputs_pii_checked": True, "frames_reviewed": False, "contact_sheet": f"clips/{sheet.name}", "note": note, "track": f"clips/{name}.track.json", "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}]
    reg.write_text(json.dumps(d, indent=1) + "\n")


def c_root():
    """sudo waits for a password nobody has typed; the other terminal asks who is running it."""
    sh("docker exec debian rm -rf /run/sudo/ts"); d = Desk([("Terminal 1", "debian", "you"), ("Terminal 2", "debian", "you")]); f = Film("root", d); time.sleep(0.6)
    f.type("ask", 0, "sudo whoami", wait=1.6); f.type("look", 1, "ps -C sudo -o user,cmd", wait=0.4); f.mark("seen", 1); time.sleep(3)
    f.type("pw", 0, PW["you"], wait=2.2, delay=110); f.done(); d.close()


def c_stars():
    """The same password typed into the classic sudo and into Ubuntu 26.04's new one."""
    sh("docker exec debian rm -rf /run/sudo/ts; docker exec ubuntu rm -rf /run/sudo-rs"); d = Desk([("Debian 13", "debian", "you"), ("Ubuntu 26.04", "ubuntu", "you")]); f = Film("stars", d); time.sleep(0.6)
    f.type("a", 0, "sudo whoami", wait=0.7); f.type("b", 1, "sudo whoami", wait=1.0)
    f.type("pw1", 0, PW["you"], enter=False, wait=1.4, delay=130); f.type("pw2", 1, PW["you"], enter=False, wait=1.8, delay=130)
    sh(f"xdotool windowfocus {d.ids[0]} key Return"); time.sleep(0.2); sh(f"xdotool windowfocus {d.ids[1]} key Return"); time.sleep(1.6); f.done(); d.close()


def c_ticket():
    """Terminal 1 has just answered; terminal 2 is asked again."""
    sh("docker exec debian rm -rf /run/sudo/ts"); d = Desk([("Terminal 1", "debian", "you"), ("Terminal 2", "debian", "you")]); f = Film("ticket", d); time.sleep(0.5)
    f.type("one", 0, "sudo whoami", wait=0.8); f.type("pw", 0, PW["you"], wait=1.2, delay=90); f.type("two", 0, "sudo whoami", wait=1.6); f.type("other", 1, "sudo whoami", wait=1.5); f.mark("asked", 1); time.sleep(2.5); f.done(); d.close()


def c_insults():
    """Debian builds sudo with its insults in, switched off. One line in the rules switches them on. Which one you get is random."""
    subprocess.run(["docker", "exec", "-i", "debian", "bash", "-c", "cat > /etc/sudoers.d/insults; chmod 440 /etc/sudoers.d/insults; rm -rf /run/sudo/ts"], input="Defaults insults\n", text=True)
    want = ["penguins", "ferret", "Rocket Scientist", "human error", "stress pill", "type like i drive", "Dave"]
    for take in range(40):   # each take is filmed; the first one with a line worth reading out is kept
        sh("docker exec debian rm -rf /run/sudo/ts"); d = Desk([("Terminal", "debian", "you")], size=54); log = TMP / "log"; log.unlink(missing_ok=True); f = Film("insults", d); time.sleep(0.4)
        f.type("ask", 0, "sudo whoami", wait=0.7); f.type("wrong", 0, "letmein", wait=2.3, delay=80); f.mark("said", 0); time.sleep(0.2); said = sh(f"cat {TMP}/t0.log")
        if any(w in said for w in want):
            time.sleep(2.6); f.type("right", 0, PW["you"], wait=1.6, delay=80); f.done(f"take {take + 1}"); d.close(); print(said); break
        f.f.communicate(b"q"); d.close()
    sh("docker exec debian rm /etc/sudoers.d/insults")


if __name__ == "__main__":
    for n in sys.argv[1:] or ["root", "stars", "ticket", "insults"]: globals()["c_" + n](); print(n)
