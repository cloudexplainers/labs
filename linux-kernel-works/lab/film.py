"""Films the small computer (pc.sh) in two terminals, one above the other, on a virtual screen of 2560x1440. python3 film.py [freeze|crash]
freeze: the PC's screen above, a debugger that can stop the whole PC below. crash: a clock on the PC above, a shell on the same PC below."""
import hashlib, json, os, re, subprocess, sys, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parents[1]
CLIPS, TMP, VM = HERE / "clips", Path("/tmp/lab/film"), Path(os.environ.get("VM", "/tmp/lab/vm"))
CLIPS.mkdir(exist_ok=True); TMP.mkdir(exist_ok=True, parents=True)
os.environ["DISPLAY"] = ":9"
JB = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"
BG, INK, BAR, EDGE, FG = "#0b2230", "#06141c", "#123a4a", "#2f7083", "#e9f7f4"


def sh(c): return subprocess.run(["bash", "-c", c], capture_output=True, text=True).stdout.strip()


class Desk:
    def __init__(self, wins, size=46, split=None):
        if not sh("pgrep -f 'Xvfb :9'"):
            subprocess.Popen(["Xvfb", ":9", "-screen", "0", "2560x1440x24", "-noreset"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5)
        im = Image.new("RGB", (2560, 1440), BG); d = ImageDraw.Draw(im); f = ImageFont.truetype(JB, 38); self.box, self.ids = [], []
        gap, w = 36, 2560 - 72; hs = split or [(1440 - 36 * 3) // 2] * 2; y = gap
        for (title, _), h in zip(wins, hs):
            x = gap; d.rounded_rectangle([x, y, x + w, y + h], 26, fill=INK, outline=EDGE, width=5); d.rounded_rectangle([x + 5, y + 5, x + w - 5, y + 84], 24, fill=BAR); d.rectangle([x + 5, y + 50, x + w - 5, y + 84], fill=BAR)
            d.text((x + 34, y + 18), title, font=f, fill="#d6f2ec"); self.box.append((x + 30, y + 100, w - 60, h - 116)); y += h + gap
        im.save(TMP / "bg.png"); sh(f"feh --bg-center {TMP}/bg.png"); time.sleep(0.8)
        [f.unlink() for f in TMP.glob("t*.log")]
        sizes = size if isinstance(size, list) else [size] * len(wins)
        for i, (title, cmd) in enumerate(wins):
            x, y, w_, h_ = self.box[i]
            subprocess.Popen(["xterm", "-name", f"t{i}", "-fa", "JetBrains Mono:bold", "-fs", str(sizes[i]), "-bg", INK, "-fg", FG, "-cr", "#ffd166", "-b", "0", "-bw", "0", "+sb", "-l", "-lf", str(TMP / f"t{i}.log"), "-geometry", f"+{x}+{y}", "-e", "bash", "-c", cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(1.0); wid = sh(f"xdotool search --classname '^t{i}$' | tail -1"); sh(f"xdotool windowmove {wid} {x} {y} windowsize {wid} {w_} {h_}"); self.ids.append(wid)
        time.sleep(0.5)


class Film:
    def __init__(self, name, desk):
        self.name, self.events, self.raw, self.d = name, [], TMP / f"{name}.raw.mp4", desk; self.raw.unlink(missing_ok=True)
        self.f = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab", "-draw_mouse", "0", "-framerate", "30", "-video_size", "2560x1440", "-i", ":9", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", str(self.raw)], stdin=subprocess.PIPE)
        while not (self.raw.exists() and self.raw.stat().st_size): time.sleep(0.03)
        self.t0 = time.time()

    def t(self): return round(time.time() - self.t0, 3)

    def mark(self, id_, win=0, do="mark"):
        x, y, w, h = [v / 2 for v in self.d.box[win]]; self.events.append({"id": id_, "do": do, "t": self.t(), "end": self.t(), "box": [round(x), round(y), round(w), round(h)], "x": x + w / 2, "y": y + h / 2, "around": []})

    def until(self, t): time.sleep(max(0, t - self.t()))

    def type(self, id_, win, text, wait=1.0, delay=70, enter=None):
        sh(f"xdotool windowfocus {self.d.ids[win]}"); time.sleep(0.15); self.mark(id_, win, "type")
        subprocess.run(["xdotool", "type", "--delay", str(delay), text]); self.events[-1]["end"] = self.t(); time.sleep(0.35); enter and self.until(enter); sh("xdotool key Return"); self.mark(id_ + "_enter", win); time.sleep(wait)

    def done(self, source, note=""):
        self.f.communicate(b"q"); dst, sheet = CLIPS / f"{self.name}.mp4", CLIPS / f"{self.name}.sheet.jpg"
        sh(f"ffmpeg -y -loglevel error -i {self.raw} -r 30 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -g 30 -movflags +faststart -an {dst} && ffmpeg -y -loglevel error -i {dst} -vf 'fps=1,scale=640:-1,tile=4x6' -frames:v 1 {sheet}")
        dur = float(sh(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {dst}"))
        (CLIPS / f"{self.name}.track.json").write_text(json.dumps({"version": 1, "clip": dst.name, "viewport": [1280, 720], "duration_s": round(dur, 3), "events": self.events}, indent=1) + "\n")
        reg = HERE / "clips.json"; d = json.loads(reg.read_text()) if reg.exists() else {"version": 1, "clips": []}
        d["clips"] = [c for c in d["clips"] if c["name"] != self.name] + [{"name": self.name, "file": f"clips/{dst.name}", "source_kind": "x11_walkthrough", "source": source, "width": 2560, "height": 1440, "fps": 30, "duration_s": round(dur, 3), "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(),
            "redacted_boxes": [], "inputs_pii_checked": True, "frames_reviewed": False, "contact_sheet": f"clips/{sheet.name}", "note": note, "track": f"clips/{self.name}.track.json", "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}]
        reg.write_text(json.dumps(d, indent=1) + "\n"); print(self.name, round(dur, 1), [(e["id"], e["t"]) for e in self.events])


def pc(append, *extra):
    sh("pkill qemu-system; pkill xterm; pkill socat"); time.sleep(0.5)
    p = subprocess.Popen(["qemu-system-x86_64", "-m", "512", "-smp", "1", "-kernel", *[str(x) for x in (VM / "x/boot").glob("vmlinuz-*")], "-initrd", str(VM / "pc.gz"), "-append", f"nokaslr quiet loglevel=4 {append}", "-display", "none",
        "-chardev", f"socket,id=a,path={TMP}/a.sock,server=on,wait=off", "-serial", "chardev:a", "-chardev", f"socket,id=b,path={TMP}/b.sock,server=on,wait=off", "-serial", "chardev:b", "-no-reboot", *extra], stderr=open(TMP / "qemu.err", "w"))
    time.sleep(1); return p


def save(**kw):
    p = HERE / "demo_output.json"; d = json.loads(p.read_text()); d.update(kw); p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")


def ask(sock, cmd, wait=2.0):
    import socket
    c = socket.socket(socket.AF_UNIX); c.connect(str(sock)); c.settimeout(0.5); c.sendall(cmd.encode() + b"\n"); time.sleep(wait); got = b""
    try:
        while True: got += c.recv(65536)
    except Exception: pass
    c.close(); return got.decode(errors="replace").replace("\r", "")


def said(i):
    t = (TMP / f"t{i}.log").read_text(errors="replace"); return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07", "", t).replace("\r", "").strip()


def c_freeze():
    """The whole computer is stopped one step before hello's request, moved one step, and let go."""
    p = pc("console=ttyS1 shell=ttyS0", "-gdb", "tcp::1234")
    dump = sh(f"objdump -d {VM}/root/root/hello"); at = re.search(r"<(?:__libc_)?(?:__)?write>:.*?([0-9a-f]+):\s+0f 05", dump, re.S).group(1)
    # the kernel's own name for its front door, at the address this kernel gives in /proc/kallsyms (checked in demo_output.json)
    time.sleep(9); door = [l for l in ask(TMP / "a.sock", "grep ' entry_SYSCALL_64$' /proc/kallsyms").split("\n") if l.startswith("ffff")][0]; assert door.startswith("ffffffff81000080"), door
    ask(TMP / "a.sock", "clear", 0.6); save(freeze_door={"cmd": "pc# grep ' entry_SYSCALL_64$' /proc/kallsyms", "out": door, "note": "the frozen computer's own kernel names the address where the one step lands"})
    (TMP / "k.s").write_text(".globl entry_SYSCALL_64\n.type entry_SYSCALL_64,@function\nentry_SYSCALL_64:\n.fill 64,1,0x90\n.size entry_SYSCALL_64,64\n")
    sh(f"cd {TMP} && as k.s -o k.o && ld -Ttext=0xffffffff81000080 -e entry_SYSCALL_64 k.o -o k.elf")
    (TMP / "g.gdb").write_text(f"set pagination off\nset confirm off\nset print thread-events off\nset style enabled off\nadd-symbol-file {TMP}/k.elf\ntarget remote :1234\nhbreak *0x{at}\ndefine mode\nprintf \"The processor is in mode %d\\n\", $cs & 3\nend\nset prompt (freeze) \nshell clear\ncontinue\n")
    d = Desk([("A computer with one program: hello", f"stty raw -echo; socat - UNIX-CONNECT:{TMP}/a.sock"), ("The debugger: it can stop that whole computer", f"clear; gdb -q -nx -ex 'set logging enabled off' -x {TMP}/g.gdb {VM}/root/root/hello 2>/dev/null")], size=56, split=[450, 882])
    ask_enter = sh(f"xdotool windowfocus {d.ids[0]} key ctrl+l"); time.sleep(5); f = Film("freeze", d); time.sleep(0.6)
    f.type("run", 0, "./hello", wait=2.6); f.type("mode1", 1, "mode", wait=1.8); f.type("step", 1, "stepi", wait=1.8); f.type("mode2", 1, "mode", wait=2.4); f.type("go", 1, "continue", wait=3)
    f.done("a real computer in QEMU running Ubuntu's 7.0 kernel, stopped from outside with gdb"); save(freeze_pc={"cmd": "the computer's screen (film: freeze)", "out": said(0)[-300:]}, freeze_debugger={"cmd": "the debugger (film: freeze). mode is our one-line helper: it prints the last two bits of the processor's cs register, which are its privilege level", "out": said(1)[-700:]}); p.kill(); sh("pkill xterm")


def short(t):
    """The shell's own lines up to the crash command, then [...] for the kernel's long report, then its last line."""
    t = t[t.index("./busy &") - 6:] if "./busy &" in t else t; cmd = "echo c > /proc/sysrq-trigger"; assert "Killed" in t and cmd in t, t[:600]
    return t[:t.index(cmd) + len(cmd)] + "\n[...]\n" + t.strip().split("\n")[-1]


def c_crash():
    """A program is killed and the clock runs on. Then the kernel is crashed and the clock stops."""
    p = pc("console=ttyS1 shell=ttyS1 clock=1")
    d = Desk([("Terminal 1: a clock", f"stty raw -echo; socat - UNIX-CONNECT:{TMP}/a.sock"), ("Terminal 2: the same computer", f"stty raw -echo; socat - UNIX-CONNECT:{TMP}/b.sock")], size=[96, 38], split=[400, 932])
    time.sleep(12); sh(f"xdotool windowfocus {d.ids[1]} type clear"); sh("xdotool key Return"); time.sleep(1); f = Film("crash", d)
    # the seconds are the narration's own, so the film plays at normal speed and the clock never stands still before the crash
    f.until(3.3); f.type("busy", 1, "./busy &", wait=0); f.until(6.6); f.type("kill", 1, "kill -9 $!", wait=0.45, enter=7.9); sh("xdotool key Return"); f.mark("killed", 1)
    f.until(14.6); f.type("crash", 1, "echo c > /proc/sysrq-trigger", wait=0, enter=22.5); f.until(43.5); f.done("a real computer in QEMU running Ubuntu's 7.0 kernel"); save(crash_shell={"cmd": "terminal 2 (film: crash)", "out": short(said(1))}, crash_clock={"cmd": "terminal 1 (film: crash), the last time it showed", "out": re.findall(r"\d\d:\d\d:\d\d\.\d", (TMP / "t0.log").read_text(errors="replace"))[-1]}); p.kill(); sh("pkill xterm")


if __name__ == "__main__":
    for n in sys.argv[1:] or ["freeze", "crash"]: globals()["c_" + n]()
