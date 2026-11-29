"""P189 lab, run on a Google Colab GPU runtime in the background by colab_start.py (see colab_run.command).

Sets up Ollama with Llama 3.1 8B (Q4_K_M) on the Colab VM, makes a user `jess` with the text helper
(company.md, ask, crowd) in ~/helper, and runs every step the video shows as jess. Each step's command and real
output go to /content/out/demo_output.json; every measured run also goes to /content/out/runs.jsonl.
The CPU and GPU runs happen on the same VM with the same model file: --cpu keeps every layer off the GPU.
"""
import json, os, re, shlex, subprocess, time, tarfile

OUT = "/content/out"
os.makedirs(OUT, exist_ok=True)
LAB = "/content/lab"
LOG = f"{OUT}/runs.jsonl"
steps = {}


def sh(cmd, check=True):
    r = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True)
    if check and r.returncode:
        raise SystemExit(f"FAILED: {cmd}\n{r.stdout}\n{r.stderr}")
    return r.stdout


def step(key, cmd, show=True, width=44, check=None):
    with open("/tmp/step.sh", "w") as f:
        f.write(f"export LD_LIBRARY_PATH={shlex.quote(os.environ.get('LD_LIBRARY_PATH', ''))}:/usr/lib64-nvidia "
                f"PATH=/usr/local/bin:/usr/bin:/bin:/usr/lib64-nvidia/bin:/opt/bin\n"
                f"cd ~/helper && export WIDTH={width} ASK_LOG={LOG} && {cmd}\n")
    os.chmod("/tmp/step.sh", 0o755)
    t = time.time()
    r = subprocess.run(["su", "-", "jess", "-c", "bash /tmp/step.sh"], capture_output=True, text=True)
    out = (r.stdout + r.stderr).rstrip()
    print(f"--- {key} ({time.time() - t:.0f} s)\n$ {cmd}\n{out}", flush=True)
    if r.returncode:
        raise SystemExit(f"{key} failed")
    if check and not check(out):
        tries = getattr(step, "tries", {}).get(key, 0) + 1
        step.tries = {**getattr(step, "tries", {}), key: tries}
        print(f"{key}: attempt {tries} ran at CPU speed; restarting Ollama and running it again", flush=True)
        if tries >= 3:
            raise SystemExit(f"{key} failed its check 3 times (a GPU run that ran at CPU speed)")
        fresh()
        return step(key, cmd, show=show, width=width, check=check)
    if show:
        steps[key] = {"cmd": f"jess@colab:~/helper$ {cmd}", "out": out}
    json.dump(steps, open(f"{OUT}/demo_output.json", "w"), indent=1)


print(sh("nvidia-smi -L"), flush=True)
sh("apt-get -qq update && apt-get -qq install -y zstd pciutils lshw >/dev/null")
sh("curl -fsSL https://ollama.com/install.sh | sh > /tmp/ollama-install.log 2>&1")
env = dict(os.environ, OLLAMA_NUM_PARALLEL="8", OLLAMA_KEEP_ALIVE="30m", OLLAMA_HOST="127.0.0.1:11434")


def fresh():
    """A clean Ollama server before each timed run: after a CPU-only load, the next GPU load sometimes came up
    without the GPU (\"no usable GPU found\" in its log) while ollama ps still said 100% GPU."""
    subprocess.run(["pkill", "-f", "ollama"], capture_output=True)
    time.sleep(3)
    subprocess.Popen(["ollama", "serve"], env=env, stdout=open("/tmp/ollama.log", "a"), stderr=subprocess.STDOUT,
                     start_new_session=True)
    for _ in range(60):
        if subprocess.run(["ollama", "list"], capture_output=True).returncode == 0:
            return
        time.sleep(1)
    raise SystemExit("ollama did not start")


fresh()
sh("ollama pull llama3.1:8b >/dev/null 2>&1")
sh("id jess >/dev/null 2>&1 || useradd -m -s /bin/bash jess")
sh(f"mkdir -p /home/jess/helper && cp {LAB}/company.md /home/jess/helper/ && chown -R jess:jess /home/jess/helper")
sh(f"install -m 755 {LAB}/ask.py /usr/local/bin/ask && install -m 755 {LAB}/crowd.py /usr/local/bin/crowd")
sh(f"cp {LAB}/company.md /usr/local/bin/company.md")
open(LOG, "w").close()
os.chmod(LOG, 0o666)
os.chmod(OUT, 0o777)

Q = '"Can Mike fix a leak at my house tomorrow morning?"'
step("gpu_name", "nvidia-smi --query-gpu=name,memory.total --format=csv", width=80)
step("cpu_name", "lscpu | grep -E '^(Model name|CPU\\(s\\))'", width=80)
step("ram", "free -h | head -2", width=80)
step("models", "ollama list", width=80)
step("wc_page", "wc -w company.md")
fresh()
step("ask_cpu", f"ask --cpu {Q}")
step("ps_cpu", "ollama ps | cut -c1-50", width=80)
fresh()
step("ask_gpu", f"ask --gpu {Q}", check=lambda o: float(re.search(r"^read .* ([\d.]+)/s$", o, re.M).group(1)) > 500)
step("ps_gpu", "ollama ps | cut -c1-50", width=80)
step("vram", "nvidia-smi --query-gpu=memory.used,memory.total --format=csv", width=80)
fresh()
step("ask_half", f"ask --layers 16 {Q}")
step("ps_half", "ollama ps | cut -c1-56", width=80)
fresh()
step("crowd_cpu1", "crowd --cpu 1")
step("crowd_cpu8", "crowd --cpu 8")
fresh()
step("crowd_gpu1", "crowd --gpu 1", check=lambda o: float(re.search(r"each customer\s+([\d.]+)", o).group(1)) > 25)
step("crowd_gpu8", "crowd --gpu 8")
# repeats, for the spread (not shown)
fresh()
step("ask_cpu_2", f"ask --cpu {Q}", show=False)
fresh()
step("ask_gpu_2", f"ask --gpu {Q}", show=False, check=lambda o: float(re.search(r"^read .* ([\d.]+)/s$", o, re.M).group(1)) > 500)
step("show", "ollama show llama3.1:8b | head -12", width=80)
sh(f"cp /tmp/ollama.log {OUT}/ollama.log; nvidia-smi > {OUT}/nvidia-smi.txt; lscpu > {OUT}/lscpu.txt")
with tarfile.open("/content/out.tar", "w") as t:
    t.add(OUT, arcname="out")
print("LAB DONE", flush=True)
