#!/usr/bin/env python3
"""P188 lab driver (runs on the Mac): one real Google Colab T4 GPU, driven with Google's colab CLI.

  colab_lab.py start [run_lab args]   new T4 session if none, upload helpbot/, start helpbot/run_lab.py in the background
  colab_lab.py poll [chars]           the end of the lab's log
  colab_lab.py fetch                  download raw_output.json and write ../demo_output.json
  colab_lab.py stop                   release the GPU
"""
import json, re, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLAB = str(Path.home() / ".venvs/colab/bin/colab")
S = "p188-t4"
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def colab(*args, timeout=600, tries=4):
    text = ""
    for t in range(tries):
        try:
            r = subprocess.run([COLAB, *args], capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            print("  timeout", args[:3], flush=True); continue
        text = ANSI.sub("", r.stdout + r.stderr)
        if r.returncode == 0 and "HTTPError" not in text and "Service Unavailable" not in text:
            return text
        print(f"  retry {t + 1}: {text[-300:]}", flush=True)
        time.sleep(15)
    return text


def exec_file(src: str, timeout=300):
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(src)
    out = colab("exec", "-s", S, "-f", f.name, "--timeout", str(timeout))
    return "\n".join(l for l in out.splitlines() if not l.startswith("[colab]"))


cmd = sys.argv[1]
if cmd == "start":
    if "Hardware: T4" not in colab("status", "-s", S, tries=1):
        print(colab("new", "-s", S, "--gpu", "T4", tries=1))
        time.sleep(20)
        print(colab("status", "-s", S))
    print(exec_file('import subprocess; print(subprocess.run("pkill -f run_lab.py; pkill -f finetune.py; sleep 2; nvidia-smi --query-gpu=memory.used --format=csv", shell=True, capture_output=True, text=True).stdout)'))
    subprocess.run(["tar", "czf", "/tmp/helpbot.tgz", "--exclude", "__pycache__", "-C", str(HERE / "helpbot"), "."], check=True)
    print(colab("upload", "-s", S, "/tmp/helpbot.tgz", "/content/helpbot.tgz"))
    print(exec_file((HERE / "vm_start.py").read_text().replace("__ARGS__", " ".join(sys.argv[2:]))))
elif cmd == "poll":
    print(exec_file((HERE / "vm_poll.py").read_text().replace("__N__", sys.argv[2] if len(sys.argv) > 2 else "2500")))
elif cmd == "fetch":
    print(colab("download", "-s", S, "/content/raw_output.json", str(HERE / "raw_output.json")))
    raw = json.loads((HERE / "raw_output.json").read_text())
    bad = {k: v["code"] for k, v in raw.items() if v["code"]}
    assert not bad, bad
    demo = {k: {"cmd": v["cmd"], "out": v["out"]} for k, v in raw.items()}
    (HERE.parent / "demo_output.json").write_text(json.dumps(demo, indent=1) + "\n")
    print("wrote demo_output.json:", len(demo), "steps")
elif cmd == "stop":
    print(colab("stop", "-s", S))
