# How to Fix Ollama Not Using Your GPU

Video: https://youtu.be/SXIXcuZGHaM  
Written version: https://cloudexplainers.com/how-to-fix-ollama-not-using-your-gpu/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/gpu_lab.py`](lab/gpu_lab.py)
- [`lab/runs/service.json`](lab/runs/service.json)
- [`lab/runs/t4/raw.json`](lab/runs/t4/raw.json)
- [`lab/runs/t4/serverlogs/cast_ctx.log`](lab/runs/t4/serverlogs/cast_ctx.log)
- [`lab/runs/t4/serverlogs/cast_fast.log`](lab/runs/t4/serverlogs/cast_fast.log)
- [`lab/runs/t4/serverlogs/cast_slow.log`](lab/runs/t4/serverlogs/cast_slow.log)
- [`lab/runs/t4/serverlogs/hidden.cuda_-1.log`](lab/runs/t4/serverlogs/hidden.cuda_-1.log)
- [`lab/runs/t4/serverlogs/hidden.cuda_empty_id.log`](lab/runs/t4/serverlogs/hidden.cuda_empty_id.log)
- [`lab/runs/t4/serverlogs/hidden.lib_cpu.log`](lab/runs/t4/serverlogs/hidden.lib_cpu.log)
- [`lab/runs/t4/serverlogs/hidden.lib_cpu_avx2.log`](lab/runs/t4/serverlogs/hidden.lib_cpu_avx2.log)
- [`lab/runs/t4/serverlogs/kv_q8.log`](lab/runs/t4/serverlogs/kv_q8.log)
- [`lab/runs/t4/serverlogs/nodev.log`](lab/runs/t4/serverlogs/nodev.log)
- [`lab/runs/t4/serverlogs/nolib.log`](lab/runs/t4/serverlogs/nolib.log)
- [`lab/runs/t4/serverlogs/normal.log`](lab/runs/t4/serverlogs/normal.log)
- [`lab/service.Dockerfile`](lab/service.Dockerfile)
- [`lab/service_lab.py`](lab/service_lab.py)
- [`lab/toobig_lab.py`](lab/toobig_lab.py)

## Commands, in the order the video runs them

### One command

```sh
# you@pc:~$
ollama run llama3.1:8b
ollama ps     # in a second terminal
```

### Too big

```sh
# you@pc:~$
ollama list
ollama ps
grep offloaded server.log   # Ollama's log file
nvidia-smi     # 15360 MiB is 16 GB
ollama run gpt-oss:20b
ollama ps
```

### Seat taken

```sh
# you@pc:~$
ollama stop llama3.1:8b
ollama run llama3.1:8b
ollama ps
```

### 100% CPU

```sh
# you@pc:~$
systemctl is-active ollama
journalctl -u ollama | grep 'inference compute'
grep 'inference compute' server.log
systemctl is-active ollama
systemctl cat ollama | grep CUDA
sudo systemctl revert ollama   # removes ALL changes
sudo systemctl restart ollama
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
