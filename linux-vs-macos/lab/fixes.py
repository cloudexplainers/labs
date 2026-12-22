#!/usr/bin/env python3
"""The two fixes the video names, run for real and added to demo_output.json (the accuracy review asked for both).

1. sed on a Mac: the same change with the Mac's own spelling, `sed -i ''`, run on macOS itself.
2. The small script with an old and a new bash on one machine: a container whose /bin/bash is 3.2.57 (the version a Mac
   ships) and whose first bash on the PATH is 5.3, which is what a Mac looks like after `brew install bash`. The script
   still answers 5432 until its first line changes. Nothing is installed on the Mac, and the entries say it is a container.

Run on the Mac with Docker Desktop up: python3 remotion_shorts/videos/linux-vs-macos/lab/fixes.py
"""
import json
import subprocess
import tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "demo_output.json"
D = json.loads(OUT.read_text())
IMAGE = "ce-p249-two-bashes"
DOCKERFILE = "FROM bash:5.3\nCOPY --from=bash:3.2.57 /usr/local/bin/bash /bin/bash\nWORKDIR /home/dev\n"


def sh(cmd, cwd=None, stdin=None):
    r = subprocess.run(cmd, cwd=cwd, input=stdin, capture_output=True, text=True, timeout=300)
    return (r.stdout + r.stderr).rstrip("\n")


def add(key, cmd, out, note=None):
    D[key] = {"cmd": cmd, "out": out, **({"note": note} if note else {})}
    print(f"--- {key}\n{cmd}\n{out}")


with tempfile.TemporaryDirectory(prefix="ce-p249-", dir="/Users/Shared") as tmp:
    (Path(tmp) / "app.conf").write_text("port = 8080\n")
    fix = "sed -i '' 's/8080/9090/' app.conf"
    add("mac_sed_fixed", f"mac % {fix}", sh(["/bin/zsh", "-fc", fix], tmp))
    add("mac_sed_fixed_after", "mac % cat app.conf", sh(["/bin/zsh", "-fc", "cat app.conf"], tmp))

    (Path(tmp) / "Dockerfile").write_text(DOCKERFILE)
    (Path(tmp) / "ports.sh").write_text(D["ports_script"]["out"] + "\n")
    print(sh(["docker", "build", "-q", "-t", IMAGE, tmp]))
    NOTE = "In a container with both versions of bash: 3.2.57 at /bin/bash, as on a Mac, and 5.3 first on the PATH, as after brew install bash."
    one = "exec 2>&1; cp /lab/ports.sh . && chmod +x ports.sh; "   # errors and output in the order a terminal shows them
    box = lambda c: sh(["docker", "run", "--rm", "-v", f"{tmp}:/lab:ro", IMAGE, "bash", "-c", one + c])
    add("twobash_versions", "container $ /bin/bash --version | head -1; bash --version | head -1", box("/bin/bash --version | head -1; bash --version | head -1"), NOTE)
    add("twobash_old_line", "container $ head -1 ports.sh; ./ports.sh", box("head -1 ports.sh; ./ports.sh"), NOTE)
    line = "sed -i '1s|.*|#!/usr/bin/env bash|' ports.sh; "
    add("twobash_new_line", "container $ head -1 ports.sh; ./ports.sh", box(line + "head -1 ports.sh; ./ports.sh"), NOTE + " The script's first line was changed before this run.")

assert D["mac_sed_fixed_after"]["out"] == "port = 9090" and D["mac_sed_fixed"]["out"] == ""
assert D["twobash_old_line"]["out"].endswith("web runs on port 5432") and D["twobash_new_line"]["out"] == "#!/usr/bin/env bash\nweb runs on port 8080"
OUT.write_text(json.dumps(D, indent=1, ensure_ascii=False) + "\n")
print("added to demo_output.json")
