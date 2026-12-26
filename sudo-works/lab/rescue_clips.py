"""Cuts the frames of rescue.py into clips/break.mp4 and clips/rescue.mp4 with their track files. The boots (black screens, about 35 s each) are cut out; nothing else is.
The console is 1280x720 with small letters, so the clip shows its top-left 1040x585, where all the text is; the recovery menu is the card's own 720x400 text screen."""
import json, os, subprocess
from pathlib import Path
from PIL import Image
from film import CLIPS, register, sh
FILM = Path(os.environ.get("PC_WORK", "/tmp/vm")) / "film"
D = json.loads((FILM / "film.json").read_text()); E = dict(D["events"]); FPS = 30
CLIPSPEC = {"break": [("b_ok", -0.4, "b_no2_done", 2.2)], "rescue": [("grub", -0.2, "boot", 0.15), ("menu", -0.2, "r_fix_done", 0.6), ("w_ok", -0.3, "w_ok_done", 2.4)]}


def picture(f):
    im = Image.open(FILM / f).convert("RGB")
    if im.size == (720, 400): return im.resize((1920, 1067), Image.LANCZOS), 6
    if f in GRUB: return im.resize((1920, 1080), Image.LANCZOS), 0
    return im.crop((0, 0, 1040, 585)).resize((1920, 1080), Image.LANCZOS), 0


GRUB = {f for t, f in D["frames"] if E["reset"] < t < E["menu"]}
for name, segs in CLIPSPEC.items():
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-g", "30", "-movflags", "+faststart", str(CLIPS / f"{name}.mp4")], stdin=subprocess.PIPE)
    events, base, last, raw = [], 0.0, None, b""
    for a, da, b, db in segs:
        t0, t1 = E[a] + da, E[b] + db; n = round((t1 - t0) * FPS); fr = [x for x in D["frames"] if x[0] <= t1]; k = 0
        for i in range(n):
            t = t0 + i / FPS
            while k + 1 < len(fr) and fr[k + 1][0] <= t: k += 1
            if fr[k][1] != last:
                last = fr[k][1]; im, top = picture(last); page = Image.new("RGB", (1920, 1080)); page.paste(im, (0, top)); raw = page.tobytes()
            ff.stdin.write(raw)
        for id_, t in D["events"]:
            if t0 <= t <= t1: events.append({"id": id_, "do": "mark", "t": round(base + t - t0, 3), "end": round(base + t - t0, 3), "box": [0, 0, 1280, 720], "x": 640, "y": 360, "around": []})
        base += n / FPS
    ff.stdin.close(); ff.wait()
    sheet = CLIPS / f"{name}.sheet.jpg"; sh(f"ffmpeg -y -loglevel error -i {CLIPS / (name + '.mp4')} -vf 'fps=0.6,scale=640:-1,tile=4x6' -frames:v 1 {sheet}")
    register(name, CLIPS / f"{name}.mp4", sheet, events, "the screen of a real Ubuntu 26.04 virtual PC (QEMU)", "boots cut out" if name == "rescue" else "", (1920, 1080))
    print(name, round(base, 1), [(e["id"], e["t"]) for e in events])
