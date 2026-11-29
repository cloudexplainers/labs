# Google Colab: Full Tutorial for Beginners

Video: https://youtu.be/URJnyv34YrI  
Written version: https://cloudexplainers.com/google-colab-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/chart_page.html`](lab/chart_page.html)
- [`lab/chart_shot.py`](lab/chart_shot.py)
- [`lab/colab_lab.py`](lab/colab_lab.py)
- [`lab/lab_gpu_tail.log`](lab/lab_gpu_tail.log)
- [`lab/make_swaps.py`](lab/make_swaps.py)
- [`lab/shots.py`](lab/shots.py)
- [`lab/swaps.csv`](lab/swaps.csv)
- [`lab/tidy.py`](lab/tidy.py)

## Commands, in the order the video runs them

### Your first cells

```sh
(cell-1) print("Hello from Google Colab")
(cell-2) 2 + 2
(cell-6) seeds = 128
print(seeds, "packets in the swap box")
(cell-7) seeds * 2
(cell-1) seeds * 2
```

### Inside the runtime

```sh
(cell-8) !nproc
!free -h | head -2
!df -h /content | tail -1
(cell-9) !grep PRETTY /etc/os-release
!python --version
(cell-3) !ls sample_data
(cell-10) !pip list 2>/dev/null | grep -iE '^(pandas|numpy|matplotlib|scikit-learn|torch) '
(cell-5) %timeit sum(range(1_000_000))
```

### Installing packages

```sh
(cell-11) import qrcode
(cell-12) !pip install -q qrcode
(cell-13) import qrcode
qrcode.make("https://example.com/seed-swap").save("swap_qr.png")
!ls -l /content
```

### Your own data

```sh
(cell-14) !ls -l /content
(cell-1) !whoami
(cell-2) !apt-get -qq install -y tree > /dev/null
!tree -L 1 /content
(cell-15) import pandas as pd
df = pd.read_csv("swaps.csv")
print(df.shape)
df.groupby("seed")["packets"].sum().sort_values(ascending=False).head(5)
(cell-16) df.head(3)
(cell-17) df.groupby("giver")["packets"].sum().sort_values(ascending=False).head(3)
(cell-18) df["month"] = df["date"].str[5:7]
df.groupby("month").size().sort_values(ascending=False).head(3)
(cell-6) %%time
df.groupby(["seed", "giver"])["packets"].sum().nlargest(3)
(cell-5) h = pd.read_csv("sample_data/california_housing_test.csv")
print(h.shape)
h["median_house_value"].median()
(cell-4) import matplotlib.pyplot as plt
top = df.groupby("seed")["packets"].sum().sort_values().tail(5)
top.plot.barh(title="Packets swapped this year, top 5 seeds", color="seagreen")
plt.xlabel("packets"); plt.tight_layout(); plt.savefig("top_seeds.png")
!ls /content
```

### Training on the CPU

```sh
(cell-21) from torchvision import datasets, transforms
digits = datasets.MNIST("data", train=True, download=True, transform=transforms.ToTensor())
test = datasets.MNIST("data", train=False, download=True)
print(len(digits), "training digits,", len(test), "test digits")
(cell-22) import time, torch, torch.nn as nn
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
print(f"{device}: one pass over 60,000 digits in {time.time() - start:.1f} s")
```

### Restarting the kernel

```sh
(cell-25) !echo "Ask Jess about the bean lot" > notes.txt
!ls /content
(cell-1) print(seeds)
(cell-2) !ls /content
```

### Turning on the GPU

```sh
(cell-19) import torch
torch.cuda.is_available()
(cell-20) !nvidia-smi
(cell-4) !nvidia-smi --query-gpu=name,memory.total --format=csv
(cell-5) import torch
print(torch.cuda.is_available(), torch.cuda.get_device_name(0))
(cell-2) !ls /content
(cell-3) import qrcode
```

### The speed test

```sh
(cell-7) import time, torch, torch.nn as nn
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
print(f"{device}: one pass over 60,000 digits in {time.time() - start:.1f} s")
(cell-8) model.eval()
with torch.no_grad():
    x = test.data.unsqueeze(1).float().div(255).to(device)
    right = (model(x).argmax(1).cpu() == test.targets).float().mean()
print(f"reads {right:.1%} of 10,000 new digits right")
(cell-9) with torch.no_grad():
    guess = model(x[:12]).argmax(1).cpu()
print("written:", test.targets[:12].tolist())
print("model:  ", guess.tolist())
(cell-11) a = torch.rand(4096, 4096, device=device)
b = torch.rand(4096, 4096, device=device)
c = a @ b
if device == "cuda": torch.cuda.synchronize()
start = time.time()
for _ in range(10):
    c = a @ b
if device == "cuda": torch.cuda.synchronize()
print(f"{device}: 10 big multiplications in {time.time() - start:.2f} s")
```

### Free or paid

```sh
# joe@laptop:~$
colab usage
colab usage
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
