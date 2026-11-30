#!/usr/bin/env python3
"""P191 lab: Mary's flower-photo model hits "CUDA out of memory" on a real Google Colab T4, run from this Mac with
Google's colab CLI.

Every step is one notebook cell sent to a real Colab GPU runtime (one NVIDIA T4, 15 GB) with `colab exec`: the kernel
keeps its variables between cells, exactly as in the browser, and `colab restart-kernel` is the browser's Runtime >
Restart session (the cell count starts again at 1, as Jupyter's does). The code shown on screen is the code that ran;
each cell's output is saved as it came back (colour codes removed) in raw_output.json, and tidy() writes
../demo_output.json (an error's traceback cut to its last line, the error itself kept whole).

The photos: lab/flowers.py, uploaded to the runtime, turns the Oxford 102 Flowers photos (torchvision) into tensors;
they stand in for the rose society's archive (7,169 photos to learn from, 1,020 kept aside to check).
Run: python3 lab/colab_lab.py   (needs ~/.venvs/colab/bin/colab signed in; about an hour of T4, ~1.5 compute units)
     python3 lab/colab_lab.py tidy   (only rewrite demo_output.json from raw_output.json)
"""
import json, re, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw_output.json"
OUT = HERE.parent / "demo_output.json"
COLAB = str(Path.home() / ".venvs/colab/bin/colab")
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
S = "mary-t4"
steps: dict = json.loads(RAW.read_text()) if RAW.exists() and "--resume" in sys.argv else {}
cell_no = {"n": 0}


def colab(*args, timeout=2400, tries=3):
    text = ""
    for t in range(tries):
        try:
            r = subprocess.run([COLAB, *args], capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            print(f"  timeout: colab {' '.join(args[:3])}", flush=True)
            continue
        text = ANSI.sub("", r.stdout + r.stderr)
        # A failure of the CLI's own request (Colab answering 503, a dropped connection) happens before the cell
        # runs: ask again. An error raised by the cell itself (OutOfMemoryError, NameError) is the result.
        cli_fail = any(w in text for w in ("HTTPError", "Service Unavailable", "ColabRequestError", "Connection",
                                           "lost", "not found"))
        if r.returncode == 0 or ("Error" in text and not cli_fail):
            return text
        print(f"  retry {t + 1}: colab {' '.join(args[:3])}: {text[-300:]}", flush=True)
        time.sleep(15)
    return text


def clean(text: str) -> str:
    lines = [l.rstrip() for l in text.splitlines() if not l.startswith("[colab]")]
    return "\n".join(lines).strip("\n")


def save():
    RAW.write_text(json.dumps(steps, indent=1) + "\n")


def cell(key, code, timeout=900):
    """Run one notebook cell; record '(cell-N) code' and its output."""
    cell_no["n"] += 1
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(code + "\n")
    t = time.time()
    out = clean(colab("exec", "-s", S, "-f", f.name, "--timeout", str(timeout)))
    took = time.time() - t
    print(f"--- {key} ({took:.0f} s)\n{code}\n>>>\n{out[-1500:]}\n", flush=True)
    steps[key] = {"cmd": f"(cell-{cell_no['n']}) {code}", "out": out, "took_s": round(took, 1)}
    save()
    return out


def restart(key):
    out = clean(colab("restart-kernel", "-s", S))
    steps[key] = {"cmd": "Runtime > Restart session", "out": out}
    save()
    cell_no["n"] = 0
    print(f"--- {key}: restart\n{out}\n", flush=True)


GPU = "!nvidia-smi --query-gpu=name,memory.total,memory.used --format=csv"
USED = "!nvidia-smi --query-gpu=memory.used,memory.total --format=csv"

SETUP = """import time, torch, torch.nn as nn, torch.nn.functional as F
from torch.utils.data import DataLoader, TensorDataset
from torchvision import models
from flowers import load_photos, flower_names
photos, labels = load_photos({size})
val_photos, val_labels = load_photos({size}, "val")
print(len(photos), "photos to learn from,", len(val_photos), "to check,", len(labels.unique()), "kinds of flower")"""

TRAIN = """model = models.resnet50(weights="IMAGENET1K_V2")
model.fc = nn.Linear(2048, 102)
model = model.cuda()
opt = torch.optim.Adam(model.parameters(), lr=1e-4)
loader = DataLoader(TensorDataset(photos, labels), batch_size={bs}, shuffle=True)
start = time.time()
for x, y in loader:
    x, y = x.cuda().float(), y.cuda()
    loss = F.cross_entropy(model(x), y)
    opt.zero_grad()
    loss.backward()
    opt.step()
print(f"one epoch: {{time.time() - start:.0f}} s, peak {{torch.cuda.max_memory_allocated() / 2**30:.1f}} GiB")"""

SAVE = 'torch.save(model.state_dict(), "flowers.pt")'

VAL_LEAK = """model.eval()
val_loss = 0
val = DataLoader(TensorDataset(val_photos, val_labels), batch_size=64)
for i, (x, y) in enumerate(val):
    x, y = x.cuda().float(), y.cuda()
    val_loss += F.cross_entropy(model(x), y)
    print(f"batch {i + 1}: {torch.cuda.memory_allocated() / 2**30:.1f} GiB in use")"""

RELOAD = """model = models.resnet50()
model.fc = nn.Linear(2048, 102)
model.load_state_dict(torch.load("flowers.pt"))
model = model.cuda()"""

VAL_FIXED = """model.eval()
val_loss = 0
val = DataLoader(TensorDataset(val_photos, val_labels), batch_size=64)
with torch.no_grad():
    for i, (x, y) in enumerate(val):
        x, y = x.cuda().float(), y.cuda()
        val_loss += F.cross_entropy(model(x), y).item()
        print(f"batch {i + 1}: {torch.cuda.memory_allocated() / 2**30:.1f} GiB in use")"""

PARTS = """mib = lambda: torch.cuda.memory_allocated() / 2**20
model = models.resnet50(weights="IMAGENET1K_V2")
model.fc = nn.Linear(2048, 102)
model = model.cuda()
opt = torch.optim.Adam(model.parameters(), lr=1e-4)
a = mib(); print(f"weights       {a:5.0f} MiB")
loss = F.cross_entropy(model(photos[:64].cuda().float()), labels[:64].cuda())
b = mib(); print(f"activations   {b - a:5.0f} MiB  (64 photos)")
loss.backward()
grads = sum(p.grad.numel() * 4 for p in model.parameters()) / 2**20
print(f"gradients     {grads:5.0f} MiB")
c = mib(); opt.step()
print(f"Adam's notes  {mib() - c:5.0f} MiB")"""

SWEEP = """def two_steps(batch_size):
    model = models.resnet50(weights="IMAGENET1K_V2")
    model.fc = nn.Linear(2048, 102)
    model = model.cuda()
    opt = torch.optim.Adam(model.parameters(), lr=1e-4)
    x, y = photos[:batch_size].cuda().float(), labels[:batch_size].cuda()
    for _ in range(2):
        loss = F.cross_entropy(model(x), y)
        opt.zero_grad()
        loss.backward()
        opt.step()

for batch_size in [16, 32, 64, 128, 256]:
    torch.cuda.reset_peak_memory_stats()
    try:
        two_steps(batch_size)
        print(f"batch {batch_size:3}: peak {torch.cuda.max_memory_allocated() / 2**30:4.1f} GiB")
    except torch.OutOfMemoryError:
        print(f"batch {batch_size:3}: out of memory")"""

DEFINE = """from torch.utils.checkpoint import checkpoint

def forward_saving_memory(model, x):
    x = model.maxpool(model.relu(model.bn1(model.conv1(x))))
    for layer in [model.layer1, model.layer2, model.layer3, model.layer4]:
        x = checkpoint(layer, x, use_reentrant=False)
    return model.fc(torch.flatten(model.avgpool(x), 1))

def train(batch_size, epochs=1, amp=False, accum=1, ckpt=False):
    model = models.resnet50(weights="IMAGENET1K_V2")
    model.fc = nn.Linear(2048, 102)
    model = model.cuda()
    opt = torch.optim.Adam(model.parameters(), lr=1e-4)
    scaler = torch.amp.GradScaler(enabled=amp)
    loader = DataLoader(TensorDataset(photos, labels), batch_size=batch_size, shuffle=True)
    torch.cuda.reset_peak_memory_stats()
    for epoch in range(epochs):
        start = time.time()
        for i, (x, y) in enumerate(loader):
            x, y = x.cuda().float(), y.cuda()
            with torch.autocast("cuda", dtype=torch.float16, enabled=amp):
                out = forward_saving_memory(model, x) if ckpt else model(x)
                loss = F.cross_entropy(out, y) / accum
            scaler.scale(loss).backward()
            if (i + 1) % accum == 0:
                scaler.step(opt)
                scaler.update()
                opt.zero_grad()
        print(f"epoch {epoch + 1}: {time.time() - start:.0f} s, peak {torch.cuda.max_memory_allocated() / 2**30:.1f} GiB")
    return model"""

CHECK = """names = flower_names()
model.eval()
right, roses = 0, 0
val = DataLoader(TensorDataset(val_photos, val_labels), batch_size=64)
with torch.no_grad():
    for x, y in val:
        guess = model(x.cuda().float()).argmax(1).cpu()
        right += (guess == y).sum().item()
        roses += ((guess == y) & (y == names.index("rose"))).sum().item()
print(f"{right} of {len(val_labels)} new photos sorted right")
print(f"roses: {roses} of {(val_labels == names.index('rose')).sum().item()}")"""


PREP = """from flowers import load_photos
for size in (224, 384):
    for part in ("train", "val"):
        print(size, part, tuple(load_photos(size, part)[0].shape))"""


def block_prep():
    """Off screen: download the photos and cache them as tensors on the VM's disk, so each setup cell only loads."""
    colab("upload", "-s", S, str(HERE / "flowers.py"), "/content/flowers.py")
    cell("prep", PREP, timeout=2400)
    restart("restart0")


def block_k1():
    """The crash, and the crash that stays."""
    cell("gpu", GPU)
    cell("setup", SETUP.format(size=224))
    cell("train256", TRAIN.format(bs=256))
    cell("still_used", USED)
    cell("train64_stuck", TRAIN.format(bs=64))
    restart("restart1")


def block_k2():
    """A clean start, one epoch at batch 64, the check that climbs."""
    cell("after_restart", USED)
    cell("setup2", SETUP.format(size=224))
    cell("train64", TRAIN.format(bs=64))
    cell("save", SAVE)
    cell("val_leak", VAL_LEAK)
    cell("val_leak_used", USED)
    restart("restart2")


def block_k3():
    """The same check, under no_grad."""
    cell("setup3", SETUP.format(size=224))
    cell("reload", RELOAD)
    cell("val_fixed", VAL_FIXED)
    restart("restart3")


def block_k4():
    """What fills the memory."""
    cell("setup4", SETUP.format(size=224))
    cell("parts", PARTS)
    restart("restart4a")   # the sweep starts from an empty card, like the training cells
    cell("setup4b", SETUP.format(size=224))
    cell("sweep", SWEEP)
    restart("restart4")


def block_k5():
    """Jim's sharper photos."""
    cell("setup384", SETUP.format(size=384))
    cell("train384", TRAIN.format(bs=64))
    restart("restart5")


def block_k6():
    """Three ways to keep batch 64, and the real run."""
    cell("setup384b", SETUP.format(size=384))
    cell("define", DEFINE)
    cell("opt_b32", "model = train(32)", timeout=1500)
    cell("opt_amp", "model = train(64, amp=True)", timeout=1500)
    cell("opt_accum", "model = train(16, accum=4)", timeout=1500)
    cell("opt_ckpt", "model = train(64, ckpt=True)", timeout=1500)
    cell("final", "model = train(64, epochs=3, amp=True)", timeout=1500)
    cell("check", CHECK)
    cell("final_used", USED)


BLOCKS = {"prep": block_prep, "k1": block_k1, "k2": block_k2, "k3": block_k3, "k4": block_k4, "k5": block_k5,
          "k6": block_k6}


def run(names):
    # Colab sometimes answers "Service Unavailable" and still assigns the T4 a little later; a second `new` is then
    # refused while that one is live. So: use the session if it exists (from a clean kernel), else ask until one is.
    for t in range(20):
        if "Hardware: T4" in clean(colab("status", "-s", S, tries=1)):
            break
        print(clean(colab("new", "-s", S, "--gpu", "T4", tries=1)), flush=True)
        time.sleep(30)
    else:
        sys.exit("no T4 runtime after 20 tries")
    restart("restart_start")
    for n in names:
        BLOCKS[n]()
    if names[-1] == "k6":
        print(clean(colab("stop", "-s", S)), flush=True)


def tidy():
    """raw_output.json -> ../demo_output.json: an error keeps only its last line (the error itself, whole)."""
    raw = json.loads(RAW.read_text())
    out = {}
    for k, v in raw.items():
        t = v["out"]
        m = re.search(r"(OutOfMemoryError: CUDA out of memory\..*)$", t, re.S)
        if m:
            err = m.group(1).replace("\n", " ")
            before = [l for l in t[:m.start()].splitlines() if re.match(r"^(batch \d+:|one epoch:|epoch \d+:)", l)]
            t = "\n".join(before + [err.strip()])
        else:
            t = "\n".join(l for l in t.splitlines() if not re.match(r"^\s*\d+%\|", l))
        out[k] = {"cmd": v["cmd"], "out": t.strip("\n")}
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print(len(out), "steps ->", OUT)


if __name__ == "__main__":
    if "tidy" not in sys.argv:
        run([a for a in sys.argv[1:] if a in BLOCKS] or list(BLOCKS))
    tidy()
    print("LAB DONE", len(steps), "steps")
