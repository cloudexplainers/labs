# How to Fix Python CUDA Memory Errors in PyTorch

Video: https://youtu.be/_PCxHBHqqIo  
Written version: https://cloudexplainers.com/how-to-fix-python-cuda-memory-errors-in-pytorch/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/colab_lab.py`](lab/colab_lab.py)
- [`lab/flowers.py`](lab/flowers.py)
- [`lab/raw_output.json`](lab/raw_output.json)

## Commands, in the order the video runs them

### The usual fix

```sh
(cell-4) !nvidia-smi --query-gpu=memory.used,memory.total --format=csv
(cell-1) !nvidia-smi --query-gpu=memory.used,memory.total --format=csv
```

### Sharper photos

```sh
(cell-3) model = train(32)
(cell-4) model = train(64, amp=True)
(cell-5) model = train(16, accum=4)
(cell-6) model = train(64, ckpt=True)
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
