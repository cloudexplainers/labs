# GPU vs TPU: What's the Difference?

Video: https://youtu.be/Ja_FZL784RM  
Written version: https://cloudexplainers.com/gpu-vs-tpu-what-s-the-difference/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/colab_adopt.py`](lab/colab_adopt.py)
- [`lab/colab_lab.py`](lab/colab_lab.py)
- [`lab/colab_probe.py`](lab/colab_probe.py)
- [`lab/colab_probe_output.txt`](lab/colab_probe_output.txt)
- [`lab/out/colab_start.txt`](lab/out/colab_start.txt)
- [`lab/out/l4/lab.log`](lab/out/l4/lab.log)
- [`lab/out/l4/raw_output.json`](lab/out/l4/raw_output.json)
- [`lab/out/l4/usage.txt`](lab/out/l4/usage.txt)
- [`lab/out/t4/clocks.txt`](lab/out/t4/clocks.txt)
- [`lab/out/t4/lab.log`](lab/out/t4/lab.log)
- [`lab/out/t4/raw_output.json`](lab/out/t4/raw_output.json)
- [`lab/out/t4/usage.txt`](lab/out/t4/usage.txt)
- [`lab/out/v5e1/lab.log`](lab/out/v5e1/lab.log)
- [`lab/out/v5e1/raw_output.json`](lab/out/v5e1/raw_output.json)
- [`lab/out/v5e1/usage_both.txt`](lab/out/v5e1/usage_both.txt)
- [`lab/out/v6e1/lab.log`](lab/out/v6e1/lab.log)
- [`lab/out/v6e1/raw_output.json`](lab/out/v6e1/raw_output.json)
- [`lab/out/v6e1/usage_both.txt`](lab/out/v6e1/usage_both.txt)
- [`lab/race/chip.py`](lab/race/chip.py)
- [`lab/race/draw.py`](lab/race/draw.py)
- [`lab/race/multiply.py`](lab/race/multiply.py)
- [`lab/race/shapes.py`](lab/race/shapes.py)
- [`lab/race/shapes_torch.py`](lab/race/shapes_torch.py)
- [`lab/race/train.py`](lab/race/train.py)
- [`lab/run_lab.py`](lab/run_lab.py)
- [`lab/sources.json`](lab/sources.json)

## Commands, in the order the video runs them

### Two chips

```sh
# you@laptop:~$
colab new -s p254-gpu-t4 --gpu T4
colab new -s p254-tpu-v5e1 --tpu v5e1
```

### The rematch

```sh
# you@gpu:~/race$
python3 chip.py
python3 chip.py
python3 draw.py
```

### The catch

```sh
# you@tpu:~/race$
python3 shapes.py
# you@gpu:~/race$
python3 shapes.py
python3 shapes_torch.py
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
