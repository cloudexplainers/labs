"""The same thing in PyTorch's everyday mode on a GPU: ready-made code, no compile step."""
import time
import torch

HALF = torch.bfloat16 if torch.cuda.get_device_capability()[0] >= 8 else torch.float16   # a T4 has no bfloat16 hardware

torch.ones(8, 8, device="cuda").sum().item()          # wake the GPU up first
for rows in [1000, 1001, 1002, 1000, 1001, 1002]:
    a = torch.ones(rows, 4096, dtype=HALF, device="cuda")
    start = time.perf_counter()
    (a @ a.T).sum().item()
    print(f"{rows} rows: {(time.perf_counter() - start) * 1000:6.1f} ms")
