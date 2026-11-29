#!/usr/bin/env python3
"""P195 lab: Joe's first Google Colab notebook, run for real from this Mac with Google's colab CLI.

Every step is one notebook cell sent to a real Colab runtime with `colab exec` (the kernel keeps its variables between
cells, exactly as in the browser), or one `colab` command (new runtime, upload, restart, stop, usage). The code shown
on screen is the code that ran; each cell's output is saved as it came back (colour codes removed).
Runtime 1 is a CPU runtime, runtime 2 a T4 GPU runtime (the GPU Colab's free tier offers). Output: ../demo_output.json.
Run: python3 lab/colab_lab.py   (needs ~/.venvs/colab/bin/colab signed in; costs a few compute units)
"""
import json, re, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "demo_output.json"
COLAB = str(Path.home() / ".venvs/colab/bin/colab")
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
steps: dict = json.loads(OUT.read_text()) if OUT.exists() and "--resume" in sys.argv else {}
cell_no = {"n": 0}


def colab(*args, timeout=900, tries=4):
    for t in range(tries):
        r = subprocess.run([COLAB, *args], capture_output=True, text=True, timeout=timeout)
        text = ANSI.sub("", r.stdout + r.stderr)
        if r.returncode == 0 or "Error" in text and "Connection" not in text and "lost" not in text:
            return text
        print(f"  retry {t + 1}: colab {' '.join(args[:3])}: {text[-300:]}", flush=True)
        time.sleep(15)
    return text


def clean(text: str) -> str:
    lines = [l.rstrip() for l in text.splitlines() if not l.startswith("[colab]")]
    return "\n".join(lines).strip("\n")


def cell(key, code, session, timeout=300, image=None):
    """Run one cell; record '(cell-N) code' and its output."""
    cell_no["n"] += 1
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(code + "\n")
    t = time.time()
    extra = ["--output-image", str(HERE / image)] if image else []
    out = clean(colab("exec", "-s", session, "-f", f.name, "--timeout", str(timeout), *extra))
    print(f"--- {key} ({time.time() - t:.0f} s)\n{code}\n>>>\n{out}\n", flush=True)
    steps[key] = {"cmd": f"(cell-{cell_no['n']}) {code}", "out": out}
    OUT.write_text(json.dumps(steps, indent=1) + "\n")
    return out


def cli(key, *args, show=None):
    out = clean(colab(*args))
    print(f"--- {key}: colab {' '.join(args)}\n{out}\n", flush=True)
    steps[key] = {"cmd": f"joe@laptop:~$ colab {show or ' '.join(args)}", "out": out}
    OUT.write_text(json.dumps(steps, indent=1) + "\n")
    return out


TRAIN = """import time, torch, torch.nn as nn
torch.manual_seed(0)
device = "cuda" if torch.cuda.is_available() else "cpu"
loader = torch.utils.data.DataLoader(digits, batch_size=128, shuffle=True)
model = nn.Sequential(nn.Conv2d(1, 32, 3), nn.ReLU(), nn.Conv2d(32, 64, 3), nn.ReLU(),
                      nn.Flatten(), nn.Linear(64 * 24 * 24, 10)).to(device)
opt = torch.optim.Adam(model.parameters())
start = time.time()
for x, y in loader:
    x, y = x.to(device), y.to(device)
    loss = nn.functional.cross_entropy(model(x), y)
    opt.zero_grad(); loss.backward(); opt.step()
print(f"{device}: one pass over 60,000 digits in {time.time() - start:.1f} s")"""

TEST = """model.eval()
with torch.no_grad():
    x = test.data.unsqueeze(1).float().div(255).to(device)
    right = (model(x).argmax(1).cpu() == test.targets).float().mean()
print(f"reads {right:.1%} of 10,000 new digits right")"""

DATA = """from torchvision import datasets, transforms
digits = datasets.MNIST("data", train=True, download=True, transform=transforms.ToTensor())
test = datasets.MNIST("data", train=False, download=True)
print(len(digits), "training digits,", len(test), "test digits")"""

PREDICT = """with torch.no_grad():
    guess = model(x[:12]).argmax(1).cpu()
print("written:", test.targets[:12].tolist())
print("model:  ", guess.tolist())"""

MATMUL = """a = torch.rand(4096, 4096, device=device)
b = torch.rand(4096, 4096, device=device)
c = a @ b
if device == "cuda": torch.cuda.synchronize()
start = time.time()
for _ in range(10):
    c = a @ b
if device == "cuda": torch.cuda.synchronize()
print(f"{device}: 10 big multiplications in {time.time() - start:.2f} s")"""


def runtime_cpu():
    S = "joe-cpu"
    cli("new_cpu", "new", "-s", S)
    cell("hello", 'print("Hello from Google Colab")', S)
    cell("sum", "2 + 2", S)
    cell("sample", "!ls sample_data", S)
    cell("cpuinfo", "!grep -m1 'model name' /proc/cpuinfo", S)
    cell("timeit", "%timeit sum(range(1_000_000))", S)
    cell("var", "seeds = 128\nprint(seeds, \"packets in the swap box\")", S)
    cell("var_use", "seeds * 2", S)
    cell("machine", "!nproc\n!free -h | head -2\n!df -h /content | tail -1", S)
    cell("os", "!grep PRETTY /etc/os-release\n!python --version", S)
    cell("preinstalled", "!pip list 2>/dev/null | grep -iE '^(pandas|numpy|matplotlib|scikit-learn|torch) '", S)
    cell("missing", "import qrcode", S)
    cell("pip", "!pip install -q qrcode", S)
    cell("qr", 'import qrcode\nqrcode.make("https://example.com/seed-swap").save("swap_qr.png")\n!ls -l /content', S)
    cli("upload", "upload", "-s", S, str(HERE / "swaps.csv"), "/content/swaps.csv",
        show="upload swaps.csv")
    cell("ls_upload", "!ls -l /content", S)
    cell("pandas", 'import pandas as pd\ndf = pd.read_csv("swaps.csv")\nprint(df.shape)\n'
                   'df.groupby("seed")["packets"].sum().sort_values(ascending=False).head(5)', S)
    cell("head", "df.head(3)", S)
    cell("givers", 'df.groupby("giver")["packets"].sum().sort_values(ascending=False).head(3)', S)
    cell("months", 'df["month"] = df["date"].str[5:7]\ndf.groupby("month").size().sort_values(ascending=False).head(3)', S)
    cell("cuda_cpu", "import torch\ntorch.cuda.is_available()", S)
    cell("nvsmi_cpu", "!nvidia-smi", S)
    cell("data_cpu", DATA, S)
    cell("train_cpu", TRAIN, S)
    cell("test_cpu", TEST, S)
    cell("matmul_cpu", MATMUL, S)
    steps["usage_cpu"] = {"cmd": "joe@laptop:~$ colab usage", "out": clean(colab("usage"))}
    cell("note", '!echo "Ask Jess about the bean lot" > notes.txt\n!ls /content', S)
    cli("restart", "restart-kernel", "-s", S)
    cell_no["n"] = 0
    cell("after_restart", "print(seeds)", S)
    cell("after_restart_ls", "!ls /content", S)
    cli("stop_cpu", "stop", "-s", S)


def runtime_gpu():
    S = "joe-gpu"
    cell_no["n"] = 0
    cli("new_gpu", "new", "-s", S, "--gpu", "T4")
    cell("order", "seeds * 2", S)
    cell("gone_ls", "!ls /content", S)
    cell("gone_import", "import qrcode", S)
    cell("nvsmi", "!nvidia-smi --query-gpu=name,memory.total --format=csv", S)
    cell("cuda_gpu", "import torch\nprint(torch.cuda.is_available(), torch.cuda.get_device_name(0))", S)
    cell("data_gpu", DATA, S)
    cell("train_gpu", TRAIN, S)
    cell("test_gpu", TEST, S)
    cell("predict", PREDICT, S)
    cell("gpu_mem", "!nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv", S)
    cell("matmul_gpu", MATMUL, S)
    steps["usage_gpu"] = {"cmd": "joe@laptop:~$ colab usage", "out": clean(colab("usage"))}
    OUT.write_text(json.dumps(steps, indent=1) + "\n")
    cli("stop_gpu", "stop", "-s", S)


CHART = """import matplotlib.pyplot as plt
top = df.groupby("seed")["packets"].sum().sort_values().tail(5)
top.plot.barh(title="Packets swapped this year, top 5 seeds", color="seagreen")
plt.xlabel("packets"); plt.tight_layout(); plt.savefig("top_seeds.png")
!ls /content"""


def runtime_extra():
    """A third, CPU runtime: root access, apt, a chart, Colab's sample data."""
    S = "joe-extra"
    cell_no["n"] = 0
    cli("new_extra", "new", "-s", S)
    colab("upload", "-s", S, str(HERE / "swaps.csv"), "/content/swaps.csv")
    cell("whoami", "!whoami", S)
    cell("apt", "!apt-get -qq install -y tree > /dev/null\n!tree -L 1 /content", S)
    cell("df_again", 'import pandas as pd\ndf = pd.read_csv("swaps.csv")\ndf["packets"].sum()', S)
    cell("chart", CHART, S, image="chart.png")
    cell("housing", 'h = pd.read_csv("sample_data/california_housing_test.csv")\nprint(h.shape)\n'
                    'h["median_house_value"].median()', S)
    cell("timecell", '%%time\ndf.groupby(["seed", "giver"])["packets"].sum().nlargest(3)', S)
    cli("stop_extra", "stop", "-s", S)


def runtime_gpu_tail():
    """Finish runtime 2 when a `colab exec` hung after the training cell (the kernel had gone idle but the CLI never
    returned): the same session, the same trained model, the remaining cells."""
    S = "joe-gpu"
    cell_no["n"] = int(re.search(r"cell-(\d+)", steps["train_gpu"]["cmd"]).group(1))
    cell("test_gpu", TEST, S, timeout=120)
    cell("predict", PREDICT, S, timeout=120)
    cell("gpu_mem", "!nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv", S, timeout=120)
    cell("matmul_gpu", MATMUL, S, timeout=120)
    steps["usage_gpu"] = {"cmd": "joe@laptop:~$ colab usage", "out": clean(colab("usage"))}
    OUT.write_text(json.dumps(steps, indent=1) + "\n")
    cli("stop_gpu", "stop", "-s", S)


if __name__ == "__main__":
    if "gpu_tail" in sys.argv:
        runtime_gpu_tail()
        print("LAB DONE", len(steps), "steps")
        sys.exit(0)
    if "extra" in sys.argv:
        runtime_extra()
        print("LAB DONE", len(steps), "steps")
        sys.exit(0)
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not only or "cpu" in only:
        runtime_cpu()
    if not only or "gpu" in only:
        runtime_gpu()
    print("LAB DONE", len(steps), "steps")
