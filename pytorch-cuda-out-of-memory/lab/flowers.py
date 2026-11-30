"""Mary's photo helper, uploaded to the Colab runtime as /content/flowers.py.

The rose society's photo archive is played by the Oxford 102 Flowers photos (8,189 photos of 102 kinds of garden flower,
downloaded by torchvision): Mary trains on the "train" and "test" parts (7,169 photos) and keeps the "val" part (1,020
photos, 10 of each kind) aside to check the model. Each photo is resized, cropped square, scaled to ImageNet's colours
(what the pretrained ResNet-50 expects) and kept on the CPU as float16, so the training loop is GPU-bound. Decoded
photos are cached on the VM's disk, so a kernel restart costs seconds, not a minute.
"""
from pathlib import Path

import torch
from torch.utils.data import DataLoader
from torchvision import datasets, transforms as T

ROOT = Path("/content/data")
MEAN, STD = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]


def load_photos(size: int, part: str = "train"):
    """Every photo of `part` as one float16 tensor [N, 3, size, size], and its labels (0-101)."""
    cache = ROOT / f"photos_{part}_{size}.pt"
    if cache.exists():
        d = torch.load(cache)
        return d["photos"], d["labels"]
    prep = T.Compose([T.Resize(size), T.CenterCrop(size), T.ToTensor(), T.Normalize(MEAN, STD)])
    parts = [datasets.Flowers102(ROOT, split=s, download=True, transform=prep)
             for s in (["train", "test"] if part == "train" else ["val"])]
    n = sum(len(p) for p in parts)
    photos = torch.empty(n, 3, size, size, dtype=torch.float16)   # filled in place: no second copy in RAM
    labels = torch.empty(n, dtype=torch.long)
    i = 0
    for p in parts:
        for x, y in DataLoader(p, batch_size=64, num_workers=2):
            photos[i:i + len(x)] = x.half()
            labels[i:i + len(x)] = y
            i += len(x)
    torch.save({"photos": photos, "labels": labels}, cache)
    return photos, labels


def flower_names() -> list[str]:
    return datasets.Flowers102(ROOT, split="val", download=True).classes
