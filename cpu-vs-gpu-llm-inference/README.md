# CPU vs GPU for LLM Inference: What Actually Changes

Video: https://youtu.be/rOBzE48z4IY  
Written version: https://cloudexplainers.com/cpu-vs-gpu-for-llm-inference-what-actually-changes/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/ask.py`](lab/ask.py)
- [`lab/colab_cmd.command`](lab/colab_cmd.command)
- [`lab/colab_lab.py`](lab/colab_lab.py)
- [`lab/colab_mkdir.py`](lab/colab_mkdir.py)
- [`lab/colab_poll.py`](lab/colab_poll.py)
- [`lab/colab_run.command`](lab/colab_run.command)
- [`lab/colab_start.py`](lab/colab_start.py)
- [`lab/company.md`](lab/company.md)
- [`lab/crowd.py`](lab/crowd.py)
- [`lab/nvidia-smi.txt`](lab/nvidia-smi.txt)
- [`lab/runs.jsonl`](lab/runs.jsonl)

## Commands, in the order the video runs them

### The same model, both ways

```sh
# jess@colab:~/helper$
ollama list
lscpu | grep -E '^(Model name|CPU\(s\))'
nvidia-smi --query-gpu=name,memory.total --format=csv
ask --cpu "Can Mike fix a leak at my house tomorrow morning?"
# jess@colab:~/helper$
ollama ps | cut -c1-50
ask --gpu "Can Mike fix a leak at my house tomorrow morning?"
```

### Why writing speeds up less

```sh
# jess@colab:~/helper$
ollama show llama3.1:8b | head -12
```

### When it doesn't fit

```sh
# jess@colab:~/helper$
nvidia-smi --query-gpu=memory.used,memory.total --format=csv
ollama ps | cut -c1-50
ollama ps | cut -c1-56
ask --layers 16 "Can Mike fix a leak at my house tomorrow morning?"
```

### After the storm

```sh
# jess@colab:~/helper$
crowd --cpu 1
crowd --cpu 8
crowd --gpu 1
crowd --gpu 8
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
