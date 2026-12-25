"""Films a virtual PC from outside (runs on os-lab). QEMU's own window fills a virtual screen, ffmpeg films that screen, and
every click's moment and box go to NAME.track.json, in the format of videos/vpn-vs-proxy/lab/film.py. Boxes are in screen pixels.

  from film import Film      (q is the PC's one control channel, from pc.start or pc.Qmp)
  f = Film(q, "mint-menu"); f.click("menu", [0, 1040, 48, 40]); f.done()"""
import json, subprocess, sys, time
from pathlib import Path
from pc import DISPLAY, H, W

OUT = Path("/lab/film")


class Film:
    def __init__(self, q, name):
        self.q, self.name, self.events, self.at = q, name, [], (W / 2, H / 2)
        self.raw = OUT / f"{name}.raw.mkv"
        self.raw.unlink(missing_ok=True)
        self.ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab", "-draw_mouse", "0", "-framerate", "30", "-video_size", f"{W}x{H}", "-i", DISPLAY,
                                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", "-flush_packets", "1", str(self.raw)], stdin=subprocess.PIPE)
        while not (self.raw.exists() and self.raw.stat().st_size):
            time.sleep(0.02)
        self.t0 = time.time()

    def mark(self, id_, box, do="mark"):
        x, y, w, h = box
        t = round(time.time() - self.t0, 3)
        self.events.append({"id": id_, "do": do, "t": t, "end": t, "box": box, "x": x + w / 2, "y": y + h / 2, "around": []})

    def glide(self, x, y, s=0.45):
        x0, y0 = self.at
        n = int(s * 60)
        for i in range(1, n + 1):
            k = i / n
            k = k * k * (3 - 2 * k)
            self.q.move(x0 + (x - x0) * k, y0 + (y - y0) * k)
            time.sleep(s / n)
        self.at = (x, y)

    def click(self, id_, box, wait=0.9, b="left", n=1):
        self.glide(box[0] + box[2] / 2, box[1] + box[3] / 2)
        time.sleep(0.15)
        self.mark(id_, box, "click")
        self.q.click(b=b, n=n)
        time.sleep(wait)

    def type(self, id_, box, text, wait=0.5):
        self.mark(id_, box, "type")
        self.q.text(text)
        self.events[-1]["end"] = round(time.time() - self.t0, 3)
        time.sleep(wait)

    def done(self):
        self.ff.communicate(b"q", timeout=30)
        mp4 = OUT / f"{self.name}.mp4"
        run = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, a)], check=True)
        run("-i", self.raw, "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-g", "30", "-movflags", "+faststart", "-an", mp4)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True, check=True).stdout)
        run("-i", mp4, "-vf", f"fps={min(1, 25 / dur):.5f},scale=640:-1,tile=5x5", "-frames:v", "1", OUT / f"{self.name}.sheet.jpg")
        (OUT / f"{self.name}.track.json").write_text(json.dumps({"version": 1, "clip": mp4.name, "viewport": [W, H], "duration_s": round(dur, 3), "events": self.events}, indent=1) + "\n")
        self.raw.unlink()
        print(self.name, round(dur, 1), "s;", round(mp4.stat().st_size / 1e6, 2), "MB;", [(e["id"], e["t"]) for e in self.events], flush=True)
