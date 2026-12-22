#!/usr/bin/env python3
"""P254 lab driver (runs on the Mac): the same race on a rented Colab GPU and a rented Colab TPU.

  colab_lab.py start gpu|tpu      new session if none, upload lab/race, start run_lab.py on the VM in the background
  colab_lab.py poll gpu|tpu [n]   the end of the VM's log
  colab_lab.py fetch gpu|tpu      download raw_output.json (and the film) into lab/out/<chip>/
  colab_lab.py stop gpu|tpu       release the chip
  colab_lab.py merge [gpu chip] [tpu chip] [more chips]
                                  lab/out/<chip>/raw_output.json -> ../demo_output.json: the first two as gpu.* and tpu.*
                                  (the race in the video), any more as <chip>.* (a second pair, for comparison)
Environment: GPU (default T4), TPU (default v5e1): the chips Colab starts; JAX_VERSION (pin the same JAX on both).
Sessions are p254-<gpu|tpu>-<chip>, so a T4 and an H100 never share one.
"""
import json, os, re, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLAB = str(Path.home() / ".venvs/colab/bin/colab")
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
cmd, M = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] != "merge" else "")
CHIP = os.environ.get("GPU", "T4") if M == "gpu" else os.environ.get("TPU", "v5e1")
S = f"p254-{M}-{CHIP.lower()}"
OUT = HERE / "out" / CHIP.lower()


def colab(*args, timeout=600, tries=4):
    text = ""
    for t in range(tries):
        try:
            r = subprocess.run([COLAB, *args], capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            print("  timeout", args[:3], flush=True)
            continue
        text = ANSI.sub("", r.stdout + r.stderr)
        if r.returncode == 0 and "HTTPError" not in text and "Service Unavailable" not in text:
            return text
        print(f"  retry {t + 1}: {text[-300:]}", flush=True)
        time.sleep(15)
    return text


def exec_src(src, timeout=300):
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(src)
    out = colab("exec", "-s", S, "-f", f.name, "--timeout", str(timeout))
    return "\n".join(l for l in out.splitlines() if not l.startswith("[colab]"))


if cmd == "start":
    st = colab("status", "-s", S, tries=1)
    if "Hardware" not in st:
        kind = ["--gpu", CHIP] if M == "gpu" else ["--tpu", CHIP]
        print(colab("new", "-s", S, *kind, tries=1))
        time.sleep(20)
        print(colab("status", "-s", S))
    subprocess.run(["tar", "czf", f"/tmp/{S}.tgz", "--exclude", "__pycache__", "--exclude", "out", "--exclude", "*.npy",
                    "-C", str(HERE), "race", "run_lab.py"], check=True)
    print(colab("upload", "-s", S, f"/tmp/{S}.tgz", "/content/lab.tgz"))
    print(exec_src(f"""
import subprocess, os
if subprocess.run(["pgrep", "-f", "run_lab.py"], capture_output=True).returncode == 0:
    print("already running")
else:
    subprocess.run("rm -rf /content/lab && mkdir -p /content/lab && tar xzf /content/lab.tgz -C /content/lab", shell=True, check=True)
    env = dict(os.environ, JAX_VERSION={os.environ.get("JAX_VERSION", "")!r})
    subprocess.Popen(["python3", "-u", "/content/lab/run_lab.py", {M!r}], cwd="/content", env=env,
                     stdout=open("/content/lab.log", "w"), stderr=subprocess.STDOUT, start_new_session=True)
    print("started")
"""))
elif cmd == "poll":
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 2500
    print(exec_src(f"print(open('/content/lab.log').read()[-{n}:])"))
elif cmd == "fetch":
    OUT.mkdir(parents=True, exist_ok=True)
    for f in ["raw_output.json", "lab.log"]:
        print(colab("download", "-s", S, f"/content/{f}", str(OUT / f)))
    for f in ["film.mp4", "film-000.png", "film-120.png"]:
        print(colab("download", "-s", S, f"/content/race/{f}", str(OUT / f)))
elif cmd == "stop":
    print(colab("stop", "-s", S))
elif cmd == "merge":
    demo = {}
    chips = sys.argv[2:] or [os.environ.get("GPU", "T4"), os.environ.get("TPU", "v5e1")]
    for n, chip in enumerate(chips):
        raw = json.loads((HERE / "out" / chip.lower() / "raw_output.json").read_text())
        bad = {k: v["code"] for k, v in raw.items() if v["code"]}
        assert not bad, bad
        name = lambda k: k if n < 2 else chip.lower() + "." + k.split(".", 1)[1]
        demo.update({name(k): {"cmd": v["cmd"], "out": v["out"], **({} if v["camera"] else {"camera": False})} for k, v in raw.items()})
    # what Colab charges, in compute units an hour: the GPU alone, then the GPU with each TPU (the rate is account-wide)
    g = chips[0].lower()
    usage = [(g, "usage.txt", f"only the {chips[0]} running")] + [
        (c.lower(), "usage_both.txt", f"the {chips[0]} and the {c} running") if (HERE / "out" / c.lower() / "usage_both.txt").exists()
        else (c.lower(), "usage.txt", f"only the {c} running") for c in chips[1:]]
    for chip, f, what in usage:
        p = HERE / "out" / chip / f
        if p.exists():
            demo[f"colab.usage.{chip}"] = {"cmd": f"colab usage   # with {what}", "out": ANSI.sub("", p.read_text()).strip(), "camera": False}
    # the GPU's clock and power under load (out/<gpu>/clocks.txt): the readings nvidia-smi printed, one row every 3 s; the
    # reading loop put the time in front of each row, which is left out on camera (the whole file stays as .raw)
    p = HERE / "out" / g / "clocks.txt"
    if p.exists():
        text = p.read_text()
        q = re.search(r"^\$ (nvidia-smi --query-gpu=name,[^\n]*)\n(time \(UTC\), )?([^\n]+)\n((?:[\d:]+, [^\n]+\n)+)", text, re.M)
        rows = [r.split(", ", 1)[1] for r in q.group(4).strip().split("\n")]
        demo["gpu.clocks"] = {"cmd": f"you@gpu:~/race$ {q.group(1)}", "out": "\n".join([q.group(3)] + rows)}
        demo["gpu.clocks.raw"] = {"cmd": f"cat lab/out/{g}/clocks.txt   # how the readings were taken", "out": text.strip(), "camera": False}
    # how the two machines were rented (out/colab_start.txt), on the laptop that drives them
    p = HERE / "out" / "colab_start.txt"
    if p.exists():
        text = ANSI.sub("", p.read_text())
        for m, chip in (("gpu", chips[0]), ("tpu", chips[1])):
            flag = "--gpu" if m == "gpu" else "--tpu"
            c = f"colab new -s p254-{m}-{chip.lower()} {flag} {chip}"
            i = text.index("$ " + c) + len(c) + 2
            block = text[i:].split("\n$ ", 1)[0].split("\n\n=== ", 1)[0]
            lines = [x for x in block.split("\n") if x.startswith("[colab]") and "version" not in x and "colab update" not in x and "silence" not in x]
            demo[f"colab.start.{m}"] = {"cmd": f"you@laptop:~$ {c}", "out": "\n".join(lines)}   # verbatim: a real command keeps its real session name
        demo["colab.start.raw"] = {"cmd": "cat lab/out/colab_start.txt   # how the machines were rented", "out": text.strip(), "camera": False}
    # the sourced facts the script uses, each with the page it came from (lab/sources.json)
    demo.update(json.loads((HERE / "sources.json").read_text()))
    (HERE.parent / "demo_output.json").write_text(json.dumps(demo, indent=1) + "\n")
    print("wrote demo_output.json:", len(demo), "entries")
