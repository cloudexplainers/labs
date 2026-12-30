#!/usr/bin/env python3
"""P264 lab, run as root ON the rented GPU machine: Ollama on the graphics card, then each thing that pushes it off, and each fix.

  python3 gpu_lab.py [step ...]     all steps when none is named; every step can be run again alone
Results: /content/p264/raw.json (every command and its output), /content/p264/lab.log
Commands marked camera=True are typed into one interactive bash as the user "you", the way a viewer would type them.
"""
import json, os, pty, re, select, signal, subprocess, sys, time, urllib.request
from pathlib import Path

W = Path("/content/p264"); W.mkdir(parents=True, exist_ok=True)
RAWF, LOGD = W / "raw.json", W / "serverlogs"
LOGD.mkdir(exist_ok=True)
RAW = json.loads(RAWF.read_text()) if RAWF.exists() else {}
API = "http://127.0.0.1:11434"
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07|\x1b[()][A-Z0-9]")
PROMPT = "you@pc:~$ "
FITS = os.environ.get("FITS", "llama3.1:8b")                 # sits on the card with room to spare
BIG = os.environ.get("BIG", "gpt-oss:20b,gemma4:26b").split(",")   # tried in turn as "too big"
NEXT = os.environ.get("NEXT", "gemma4:12b")                  # the smaller size of the big one
ASK = "Why is the sky blue? Answer in one short paragraph."
LONG = "Explain how a bicycle stays upright, in about 200 words."


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def keep(key, cmd, out, camera=False, **kw):
    RAW[key] = {"cmd": cmd, "out": out.strip("\n"), "camera": camera, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **kw}
    RAWF.write_text(json.dumps(RAW, indent=1, ensure_ascii=False))
    log("##", key, "|", cmd[:140], "\n" + out.strip()[-900:])


def sh(key, cmd, timeout=1200):
    r = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, timeout=timeout)
    keep(key, cmd, r.stdout + r.stderr, code=r.returncode)
    return r.stdout + r.stderr


def api(path, body=None, timeout=1800):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body is not None else None, headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read() or b"{}")


# ------------------------------------------------------------------ the server, started as a plain program (no systemd in the box)
SERVER = None


def serve(name="plain", env=None, wrap=None):
    """Starts Ollama; its log is what `journalctl -u ollama` shows on a normal PC."""
    global SERVER
    stop()
    f = open(LOGD / f"{name}.log", "w")
    e = {k: v for k, v in os.environ.items() if not k.startswith(("OLLAMA", "CUDA", "GGML", "NVIDIA_VIS"))}
    e.update({"HOME": "/root", "OLLAMA_MODELS": "/content/models", **(env or {})})
    SERVER = subprocess.Popen((wrap or []) + ["ollama", "serve"], env=e, stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(120):
        try:
            api("/api/version"); break
        except Exception:
            time.sleep(0.5)
    for _ in range(60):
        if "inference compute" in (LOGD / f"{name}.log").read_text():
            break
        time.sleep(0.5)
    time.sleep(1)
    lines = [l for l in (LOGD / f"{name}.log").read_text().splitlines() if re.search("inference compute|discover|no compatible|vram-based|WARN|ERROR|error|dropping", l)]
    keep(f"serve.{name}", "ollama serve   # " + (" ".join(f"{k}={v}" for k, v in (env or {}).items()) or "no settings") + (" | in " + " ".join(wrap) if wrap else ""), "\n".join(lines))


def stop():
    global SERVER
    if SERVER:
        os.killpg(SERVER.pid, signal.SIGTERM)
        try:
            SERVER.wait(20)
        except subprocess.TimeoutExpired:
            os.killpg(SERVER.pid, signal.SIGKILL)
    subprocess.run("pkill -f 'ollama serve'; pkill -f llama-server; sleep 1", shell=True)
    SERVER = None


# ------------------------------------------------------------------ one real terminal, as "you"
class Term:
    def __init__(self, cols=110):
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.execvpe("su", ["su", "you", "-c", f"cd ~; export PS1='{PROMPT}' TERM=xterm LANG=C.UTF-8 PATH=/usr/local/bin:/usr/bin:/bin:/usr/sbin:/opt/bin; exec bash --norc --noprofile -i"], dict(os.environ))
        self.read(30)
        os.write(self.fd, f"stty -echo cols {cols} rows 50\n".encode()); self.read(10)

    def read(self, timeout):
        buf, end = b"", time.time() + timeout
        while time.time() < end:
            if select.select([self.fd], [], [], 0.5)[0]:
                try:
                    buf += os.read(self.fd, 65536)
                except OSError:
                    break
                if ANSI.sub("", buf.decode(errors="replace")).replace("\r", "").endswith(PROMPT):
                    break
        return buf.decode(errors="replace")

    def run(self, key, cmd, timeout=1800):
        t = time.time(); os.write(self.fd, (cmd + "\n").encode()); raw = self.read(timeout); secs = round(time.time() - t, 2)
        out = ANSI.sub("", re.sub(r"\r+\n", "\n", raw))
        out = "\n".join(l.split("\r")[-1] for l in out.split("\n"))
        out = out[: -len(PROMPT)] if out.endswith(PROMPT) else out
        keep(key, PROMPT + cmd, out, camera=True, secs=secs)
        return out


T = None


def cam(key, cmd, timeout=1800):
    global T
    T = T or Term()
    return T.run(key, cmd, timeout)


# ------------------------------------------------------------------ measuring
def rate(model, prompt=LONG, n=128, **opts):
    """Tokens a second as Ollama itself reports them. temperature 0 and a fixed length, so runs compare."""
    r = api("/api/generate", {"model": model, "prompt": prompt, "stream": False, "keep_alive": "10m", "options": {"temperature": 0, "seed": 1, "num_predict": n, **opts}})
    return {"write_tps": round(r["eval_count"] / (r["eval_duration"] / 1e9), 2), "read_tps": round(r["prompt_eval_count"] / (r["prompt_eval_duration"] / 1e9), 1), "tokens": r["eval_count"], "load_s": round(r["load_duration"] / 1e9, 2), "total_s": round(r["total_duration"] / 1e9, 2)}


def ps():
    m = api("/api/ps").get("models", [])
    return [{k: x.get(k) for k in ("name", "size", "size_vram", "context_length")} for x in m]


def ps_text():
    return subprocess.run(["ollama", "ps"], capture_output=True, text=True).stdout


def vram():
    return subprocess.run("nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader", shell=True, capture_output=True, text=True).stdout.strip()


def measure(key, model, runs=2, **opts):
    """Load, check where it sits, time it; the row is what the charts use."""
    subprocess.run(["ollama", "stop", model], capture_output=True); time.sleep(1.5)
    try:
        rate(model, n=8, **opts)                      # loads it
    except Exception as e:
        keep(key, f"measure {model} {opts}", f"FAILED: {e} {getattr(e, 'read', lambda: b'')()[:400]}"); return None
    p, text, v = ps(), ps_text(), vram()
    rows = [rate(model, **opts) for _ in range(runs)]
    d = {"model": model, "opts": opts, "ps": p, "ps_text": text, "vram_loaded": v, "runs": rows, "write_tps": round(sum(r["write_tps"] for r in rows) / len(rows), 2)}
    keep(key, f"measure {model} {json.dumps(opts)}", json.dumps(d, indent=1), data=d)
    return d


# ================================================================== the steps
def s_setup():
    sh("setup.apt", "export DEBIAN_FRONTEND=noninteractive; apt-get update -qq; apt-get install -y -qq zstd pciutils lshw jq curl procps >/dev/null 2>&1; id you >/dev/null 2>&1 || useradd -m -s /bin/bash you; mkdir -p /content/models; echo ok")
    sh("setup.install", "curl -fsSL https://ollama.com/install.sh | sh 2>&1 | tr '\\r' '\\n' | grep -v '^#\\|^$\\|%' | tail -20; ollama --version")
    sh("setup.machine", "nvidia-smi; lscpu | grep -E 'Model name|^CPU\\(s\\)'; free -g | head -2; cat /etc/os-release | head -2; ldconfig -p | grep -i 'libvulkan\\|libcuda.so'; ls /usr/lib/ollama /usr/local/lib/ollama 2>/dev/null")
    serve("normal")
    for m in [FITS, NEXT, *BIG]:
        sh(f"setup.pull.{m}", f"ollama pull {m} 2>&1 | tail -1 | cut -c1-200; ollama list")


def s_normal():
    """It works: what healthy looks like."""
    serve("normal")
    cam("ok.smi", "nvidia-smi")
    cam("ok.smi_short", "nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv")
    cam("ok.ps_empty", "ollama ps")
    cam("ok.run", f'ollama run {FITS} --verbose "{ASK}"')
    cam("ok.ps", "ollama ps")
    cam("ok.vram", "nvidia-smi --query-gpu=memory.used,memory.total --format=csv")
    cam("ok.show", f"ollama show {FITS}")


def s_speed():
    """The same model all on the card, and all on the processor."""
    serve("normal")
    measure("speed.gpu", FITS, runs=3)
    measure("speed.cpu", FITS, runs=2, num_gpu=0)


def s_sweep():
    """How fast is it with N of its layers on the card? Ollama's own num_gpu decides how many go there."""
    serve("normal")
    top = 33
    for n in [0, 4, 8, 12, 16, 20, 24, 26, 28, 29, 30, 31, 32, 33]:
        d = measure(f"sweep.{n:02d}", FITS, runs=2, num_gpu=n)
        if d:
            log("SWEEP", n, d["write_tps"], d["ps_text"].splitlines()[-1][:90])


def s_big():
    """A model bigger than the card's memory, then its smaller size."""
    serve("normal")
    for m in BIG:
        measure(f"big.{m}", m)
        cam(f"big.{m}.ps", "ollama ps")
        sh(f"big.{m}.log", f"grep -iE 'offload|layers|fit|KV|buffer size' {LOGD}/normal.log | tail -30 | cut -c1-260")
    measure(f"next.{NEXT}", NEXT)
    cam(f"next.{NEXT}.ps", "ollama ps")


def s_context():
    """The same model, the same card: only the context length grows."""
    serve("normal")
    for m in dict.fromkeys([FITS, NEXT]):
        for c in [4096, 8192, 16384, 32768, 65536, 98304, 131072, 262144]:
            measure(f"ctx.{m}.{c}", m, num_ctx=c)
            if c > 200000 and m == FITS:
                break


def s_kv():
    """The same long context with the notes stored smaller."""
    serve("kv_q8", {"OLLAMA_KV_CACHE_TYPE": "q8_0", "OLLAMA_FLASH_ATTENTION": "1"})
    for m in dict.fromkeys([FITS, NEXT]):
        for c in [65536, 131072]:
            measure(f"kv.{m}.{c}", m, num_ctx=c)


HOG = """
import torch, time, sys
gb = float(sys.argv[1]); t = torch.empty(int(gb * 2**30), dtype=torch.uint8, device='cuda'); t.fill_(1)
print('holding', gb, 'GB', flush=True); time.sleep(3600)
"""


def s_hog():
    """Another program is already sitting on the card's memory."""
    serve("normal")
    total, = [int(x) for x in re.findall(r", (\d+) MiB", subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", shell=True, capture_output=True, text=True).stdout)]
    (W / "other_app.py").write_text(HOG)
    gb = round(total / 1024 - 5, 1)                     # leaves about 5 GB
    p = subprocess.Popen([sys.executable, str(W / "other_app.py"), str(gb)], stdout=subprocess.PIPE, text=True); p.stdout.readline(); time.sleep(2)
    cam("hog.smi", "nvidia-smi")
    cam("hog.free", "nvidia-smi --query-gpu=memory.used,memory.free --format=csv")
    measure("hog.with", FITS)
    cam("hog.ps", "ollama ps")
    p.kill(); p.wait(); time.sleep(2)
    cam("hog.ps_after_close", "ollama ps")               # does a loaded model move back by itself?
    d = [rate(FITS) for _ in range(2)]
    keep("hog.not_reloaded", "the other program is closed, the model was not loaded again", json.dumps(d), data=d)
    cam("hog.stop", f"ollama stop {FITS}")
    measure("hog.without", FITS)
    cam("hog.ps_fixed", "ollama ps")


def s_hidden():
    """The settings that switch the card off without saying so."""
    for name, env in {"cuda_-1": {"CUDA_VISIBLE_DEVICES": "-1"}, "cuda_empty_id": {"CUDA_VISIBLE_DEVICES": "3"}, "lib_cpu": {"OLLAMA_LLM_LIBRARY": "cpu"}, "lib_cpu_avx2": {"OLLAMA_LLM_LIBRARY": "cpu_avx2"}}.items():
        serve(f"hidden.{name}", env)
        measure(f"hidden.{name}", FITS, runs=1)
        cam(f"hidden.{name}.ps", "ollama ps")
    serve("normal")
    cam("numgpu.create", f"printf 'FROM {FITS}\\nPARAMETER num_gpu 0\\n' > Modelfile && ollama create mymodel -f Modelfile 2>&1 | tail -1")
    cam("numgpu.show", "ollama show mymodel --parameters")
    measure("numgpu.run", "mymodel", runs=1)
    cam("numgpu.ps", "ollama ps")


def s_lib():
    """Ollama's own CUDA files are missing: what copying only the program, or a package without them, leaves."""
    lib = next(p for p in ("/usr/local/lib/ollama", "/usr/lib/ollama") if os.path.isdir(p))
    sh("lib.before", f"du -sh {lib}/*cuda* {lib}/vulkan; du -sh {lib}")
    sh("lib.move", f"mkdir -p /content/aside && mv {lib}/*cuda* {lib}/vulkan /content/aside/; ls {lib} | head -40")
    try:
        serve("nolib")
        measure("nolib", FITS, runs=1)
        cam("nolib.ps", "ollama ps")
        cam("nolib.smi", "nvidia-smi --query-gpu=name,driver_version,memory.used --format=csv")
    finally:
        sh("lib.back", f"mv /content/aside/* {lib}/; ls {lib} | grep -i 'cuda\\|vulkan'")
    serve("normal")


def s_nodev():
    """The driver can't be reached: the card's device files are taken away and put back (Colab's kernel can't be touched)."""
    import glob, stat
    devs = [(d, os.major(os.stat(d).st_rdev), os.minor(os.stat(d).st_rdev), stat.S_IMODE(os.stat(d).st_mode)) for d in sorted(glob.glob("/dev/nvidia*")) if stat.S_ISCHR(os.stat(d).st_mode)]
    keep("nodev.list", "ls -l /dev/nvidia*", "\n".join(map(str, devs)))
    try:
        os.mknod("/dev/p264test", stat.S_IFCHR | 0o600, os.makedev(devs[0][1], devs[0][2])); os.unlink("/dev/p264test")
    except OSError as e:
        keep("nodev.none", "mknod /dev/p264test", f"can't make device files here, so they are left alone: {e}"); return
    stop()
    try:
        for d, *_ in devs:
            os.unlink(d)
        cam("nodev.nvidia_smi", "nvidia-smi")
        serve("nodev")
        measure("nodev.speed", FITS, runs=1)
        cam("nodev.ps", "ollama ps")
    finally:
        for d, ma, mi, mode in devs:
            if not os.path.exists(d):
                os.mknod(d, stat.S_IFCHR | mode, os.makedev(ma, mi)); os.chmod(d, mode)
    cam("nodev.smi_back", "nvidia-smi --query-gpu=name,driver_version --format=csv")
    # the card is back, Ollama was not restarted: does it notice?
    measure("nodev.no_restart", FITS, runs=1)
    cam("nodev.no_restart.ps", "ollama ps")
    serve("normal")
    measure("nodev.restarted", FITS, runs=1)
    cam("nodev.restarted.ps", "ollama ps")


def s_docker():
    """The container without, then with, the one flag. Needs a working Docker (see probe)."""
    if subprocess.run("docker info", shell=True, capture_output=True).returncode:
        keep("docker.none", "docker info", "Docker does not run on this machine"); return
    stop()
    sh("docker.clean", "docker rm -f ollama 2>/dev/null; docker pull -q ollama/ollama")
    net = "--network host" if "none" in RAW.get("docker.net", {}).get("out", "") else "-p 11434:11434"
    for name, flag in (("without", ""), ("with", "--gpus=all ")):
        cam(f"docker.{name}.run", f"sudo docker run -d {flag}-v ollama:/root/.ollama {net} --name ollama ollama/ollama")
        time.sleep(6)
        cam(f"docker.{name}.log", "sudo docker logs ollama 2>&1 | grep 'inference compute'")
        sh(f"docker.{name}.pull", f"docker exec ollama ollama pull {FITS} 2>&1 | tail -1")
        measure(f"docker.{name}.speed", FITS, runs=1)
        cam(f"docker.{name}.ps", "sudo docker exec ollama ollama ps")
        cam(f"docker.{name}.rm", "sudo docker rm -f ollama")


STEPS = [("setup", s_setup), ("normal", s_normal), ("speed", s_speed), ("sweep", s_sweep), ("big", s_big), ("context", s_context), ("kv", s_kv), ("hog", s_hog), ("hidden", s_hidden), ("lib", s_lib), ("docker", s_docker), ("nodev", s_nodev)]
if __name__ == "__main__":
    want = sys.argv[1:] or [n for n, _ in STEPS]
    for n, f in STEPS:
        if n in want:
            log("=" * 20, n)
            try:
                f()
            except Exception as e:
                import traceback
                keep(f"error.{n}", n, traceback.format_exc())
    stop()
    log("LAB DONE", " ".join(want))
