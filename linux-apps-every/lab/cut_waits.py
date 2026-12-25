"""Cuts waits out of a recording: cut_waits.py <raw.mkv> <track.json> <out name> a-b a-b ...  (the kept pieces, in seconds). The window title says the waits are cut."""
import json, subprocess, sys
raw, track, name, *keep = sys.argv[1:]; K = [tuple(map(float, k.split("-"))) for k in keep]
f = "".join(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];" for i, (a, b) in enumerate(K)) + "".join(f"[v{i}]" for i in range(len(K))) + f"concat=n={len(K)}[o]"
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",raw,"-filter_complex",f,"-map","[o]","-r","30","-c:v","libx264","-preset","fast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",f"/tmp/lab/clips/{name}.mp4"],check=True)
def new(t):
    o = 0
    for a, b in K:
        if t < a: return o
        if t <= b: return o + t - a
        o += b - a
    return o
d = json.load(open(track)); d["clip"] = name + ".mp4"; d["duration_s"] = round(sum(b - a for a, b in K), 3); d["kept"] = K
for e in d["events"]: e["t"], e["end"] = round(new(e["t"]), 3), round(new(e["end"]), 3)
json.dump(d, open(f"/tmp/lab/clips/{name}.track.json", "w"), indent=1); print([(e["id"], e["t"]) for e in d["events"]])
