#!/usr/bin/env bash
# The film server takes about 20 s to be noticed; cut that wait out of the recording, and list the cut version in clips.json.
set -euo pipefail; cd "$(dirname "$0")"
RED=$(python3 -c "import json; print([e['t'] for e in json.load(open('../clips/kuma.track.json'))['events'] if e['id']=='red'][0])")
END=$(python3 -c "import json; print(json.load(open('../clips/kuma.track.json'))['duration_s'])")
python3 cut_waits.py ../clips/kuma.mp4 ../clips/kuma.track.json kuma-cut 0-4 "$(python3 -c "print($RED-1.5)")-$END"
ffmpeg -y -loglevel error -i ../clips/kuma-cut.mp4 -vf "fps=1/2,scale=480:-1,tile=4x3" -frames:v 1 ../clips/kuma-cut.sheet.jpg
python3 - <<'P'
import copy, hashlib, json
p = "../clips.json"; d = json.load(open(p)); c = copy.deepcopy(next(x for x in d["clips"] if x["name"] == "kuma")); t = json.load(open("../clips/kuma-cut.track.json"))
c.update(name="kuma-cut", file="clips/kuma-cut.mp4", track="clips/kuma-cut.track.json", contact_sheet="clips/kuma-cut.sheet.jpg", duration_s=t["duration_s"], sha256=hashlib.sha256(open("../clips/kuma-cut.mp4", "rb").read()).hexdigest())
if "fps" in c: c["fps"] = 30
d["clips"] = [x for x in d["clips"] if x["name"] != "kuma-cut"] + [c]; json.dump(d, open(p, "w"), indent=1)
P
