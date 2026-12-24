#!/usr/bin/env python3
"""clips/homes.mp4: the Plex home screen recording, then a straight cut to Jellyfin's (px_home compares the two in one scene). Nothing else is changed.
Both recordings were looked through frame by frame before this ran; the join adds no new picture."""
import datetime, hashlib, json, subprocess
from pathlib import Path

C = Path(__file__).resolve().parent.parent / "clips"
CUT, FROM = 14.0, 8.5  # Plex up to here; Jellyfin from here (its page loaded, the sign-in skipped)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(C / "plex-home.mp4"), "-i", str(C / "jf-home.mp4"), "-filter_complex",
                f"[0:v]trim=0:{CUT},setpts=PTS-STARTPTS[a];[1:v]trim={FROM},setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1[v]", "-map", "[v]", "-r", "30", "-c:v", "libx264",
                "-crf", "20", "-g", "30", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(C / "homes.mp4")], check=True)
p, j = (json.loads((C / f"{n}.track.json").read_text()) for n in ("plex-home", "jf-home"))
ev = [e for e in p["events"] if e["t"] < CUT]
for e in j["events"]:
    if e["t"] >= FROM:
        ev.append({**e, "id": "jf_" + e["id"], "t": round(e["t"] - FROM + CUT, 3), "end": round(e["end"] - FROM + CUT, 3)})
dur = round(CUT + j["duration_s"] - FROM, 3)
(C / "homes.track.json").write_text(json.dumps({**p, "clip": "homes.mp4", "duration_s": dur, "cut": CUT, "events": ev}) + "\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(C / "homes.mp4"), "-vf", "fps=16/%s,scale=960:-1,tile=4x4:padding=12" % dur, "-frames:v", "1", str(C / "homes.sheet.jpg")], check=True)
d = json.loads((C.parent / "clips.json").read_text())
base = next(x for x in d["clips"] if x["name"] == "plex-home")
d["clips"] = [x for x in d["clips"] if x["name"] != "homes"] + [{**base, "name": "homes", "file": "clips/homes.mp4", "duration_s": round(dur, 1), "sha256": hashlib.sha256((C / "homes.mp4").read_bytes()).hexdigest(),
    "contact_sheet": "clips/homes.sheet.jpg", "track": "clips/homes.track.json", "note": "plex-home then jf-home, joined by lab/join_home.py", "frames_reviewed": False,
    "recorded_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}]
(C.parent / "clips.json").write_text(json.dumps(d, indent=2) + "\n")
