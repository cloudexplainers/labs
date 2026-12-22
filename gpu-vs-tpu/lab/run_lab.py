#!/usr/bin/env python3
"""P254 lab, run ON the Colab VM: one real bash in a pty, the race commands typed into it, every output kept.

  python3 run_lab.py gpu|tpu      writes /content/raw_output.json, logs to /content/lab.log
"""
import json, os, pty, re, select, shutil, subprocess, sys, time

M = sys.argv[1]
HOME = "/content/race"
PROMPT = f"you@{M}:~/race$ "
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07")
RAW = {}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def sh(cmd):
    """Off camera: setup steps, kept in the record with their output."""
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    RAW[f"{M}.setup.{len(RAW)}"] = {"cmd": cmd, "out": (r.stdout + r.stderr)[-3000:], "code": r.returncode, "camera": False}
    log("setup", cmd, "->", r.returncode)
    return r.stdout


# --- off camera: the same JAX version on both chips, the scripts in ~/race, quiet logs
want = os.environ.get("JAX_VERSION", "")
have = sh("python3 -c 'import jax; print(jax.__version__, jax.default_backend())'").split()
if M == "tpu" and (not have or have[1] != "tpu" or (want and have[0] != want)):
    sh(f"pip install -q 'jax[tpu]{'==' + want if want else ''}'")
if M == "gpu" and (not have or have[1] != "gpu" or (want and have[0] != want)):
    sh(f"pip install -q 'jax[cuda12]{'==' + want if want else ''}'")
sh("python3 -c 'import jax; print(jax.__version__, jax.default_backend(), jax.devices())'")
sh("nvidia-smi || true; lscpu | grep -E 'Model name|^CPU\\(s\\)'; free -g | head -2")
shutil.rmtree(HOME, ignore_errors=True)
shutil.copytree("/content/lab/race", HOME)

# --- on camera: one interactive bash
pid, fd = pty.fork()
if pid == 0:
    os.chdir(HOME)
    env = dict(os.environ, PS1=PROMPT, TERM="xterm", TF_CPP_MIN_LOG_LEVEL="3", XLA_PYTHON_CLIENT_MEM_FRACTION="0.9", PYTHONWARNINGS="ignore",
               HOME="/content", COLUMNS="100", LINES="40")
    os.execvpe("bash", ["bash", "--norc", "--noprofile", "-i"], env)


def read_until_prompt(timeout):
    buf, end = b"", time.time() + timeout
    while time.time() < end:
        r, _, _ = select.select([fd], [], [], 1)
        if r:
            try:
                chunk = os.read(fd, 65536)
            except OSError:
                break
            buf += chunk
            if buf.decode(errors="replace").replace("\r", "").endswith(PROMPT):
                return buf.decode(errors="replace"), True
    return buf.decode(errors="replace"), False


read_until_prompt(20)
os.write(fd, b"stty -echo cols 100\n")
read_until_prompt(10)


def run(key, cmd, timeout=900):
    log("run", key, cmd)
    start = time.time()
    os.write(fd, (cmd + "\n").encode())
    out, ok = read_until_prompt(timeout)
    out = ANSI.sub("", out).replace("\r", "")
    out = out[: -len(PROMPT)] if out.endswith(PROMPT) else out
    os.write(fd, b"echo $?\n")
    code, _ = read_until_prompt(20)
    code = ANSI.sub("", code).replace("\r", "").replace(PROMPT, "").strip()
    RAW[f"{M}.{key}"] = {"cmd": PROMPT + cmd, "out": out.strip("\n"), "code": int(code) if code.isdigit() else -1,
                         "secs": round(time.time() - start, 1), "camera": True}
    log("  ->", RAW[f"{M}.{key}"]["code"], out.strip()[-400:])
    json.dump(RAW, open("/content/raw_output.json", "w"), indent=1)


run("chip", "python3 chip.py")
run("multiply", "python3 multiply.py")
run("draw", "python3 draw.py")
run("train", "python3 train.py")
run("shapes", "python3 shapes.py")
if M == "gpu":
    run("shapes_torch", "python3 shapes_torch.py")
# again, to see that the numbers hold
run("multiply2", "python3 multiply.py")
run("draw2", "python3 draw.py")
run("train2", "python3 train.py")
# off camera: keep the film this chip drew
run("film", "python3 draw.py --save && ls -la film*", timeout=1200)
RAW[f"{M}.film"]["camera"] = False
json.dump(RAW, open("/content/raw_output.json", "w"), indent=1)
log("LAB DONE")
