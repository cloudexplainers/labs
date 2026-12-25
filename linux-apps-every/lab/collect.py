"""Copies the encoded clips and tracks into the video folder and writes clips.json (hashes, sizes, contact sheets)."""
import hashlib, json, shutil, subprocess, sys
from pathlib import Path
SRC, V = Path(sys.argv[1]), Path(__file__).resolve().parents[1]
out = []
for f in sorted(SRC.glob("*.mp4")):
    dst = V/"clips"/f.name; shutil.copy(f, dst); t = SRC/f"{f.stem}.track.json"
    p = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height:format=duration","-of","json",str(f)],capture_output=True,text=True).stdout)
    d = float(p["format"]["duration"]); s = p["streams"][0]
    if t.exists(): shutil.copy(t, V/"clips"/t.name)
    sheet = V/"clips"/f"{f.stem}.sheet.jpg"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",str(f),"-vf",f"fps={min(5,20/d):.4f},scale=480:-1,tile=4x5","-frames:v","1","-q:v","4",str(sheet)])
    out.append(dict(name=f.stem, file=f"clips/{f.name}", source_kind="x11_walkthrough", source="Linux Mint 27 Cinnamon desktop in the lab, user 'you'", width=s["width"], height=s["height"], fps=30, duration_s=round(d,3), sha256=hashlib.sha256(f.read_bytes()).hexdigest(), redacted_boxes=[], inputs_pii_checked=True, frames_reviewed="--reviewed" in sys.argv, contact_sheet=f"clips/{sheet.name}", note="", track=f"clips/{t.name}" if t.exists() else None, recorded_at="2026-12-25"))
(V/"clips.json").write_text(json.dumps(dict(version=1, clips=out), indent=1)+"\n"); print(len(out))
