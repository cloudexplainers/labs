# RAG vs Fine-Tuning: Which One Should You Use?

Video: https://youtu.be/O-Xb0sRSUYg  
Written version: https://cloudexplainers.com/rag-vs-fine-tuning-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/colab_lab.py`](lab/colab_lab.py)
- [`lab/helpbot/ask.py`](lab/helpbot/ask.py)
- [`lab/helpbot/common.py`](lab/helpbot/common.py)
- [`lab/helpbot/docs/returns.md`](lab/helpbot/docs/returns.md)
- [`lab/helpbot/docs/shipping.md`](lab/helpbot/docs/shipping.md)
- [`lab/helpbot/docs/support.md`](lab/helpbot/docs/support.md)
- [`lab/helpbot/docs/warranty.md`](lab/helpbot/docs/warranty.md)
- [`lab/helpbot/facts.json`](lab/helpbot/facts.json)
- [`lab/helpbot/finetune.py`](lab/helpbot/finetune.py)
- [`lab/helpbot/index.py`](lab/helpbot/index.py)
- [`lab/helpbot/make_train.py`](lab/helpbot/make_train.py)
- [`lab/helpbot/quiz.py`](lab/helpbot/quiz.py)
- [`lab/helpbot/run_lab.py`](lab/helpbot/run_lab.py)
- [`lab/raw_output.json`](lab/raw_output.json)
- [`lab/vm_poll.py`](lab/vm_poll.py)
- [`lab/vm_start.py`](lab/vm_start.py)

## Commands, in the order the video runs them

### It doesn't know your docs

```sh
python3 ask.py "What is the restocking fee on an opened item?"
python3 quiz.py base
```

### RAG: look it up

```sh
python3 index.py
python3 ask.py --rag "What is the restocking fee on an opened item?"
python3 quiz.py rag
python3 ask.py --rag "What do you charge for a return label?"
```

### Fine-tuning: train it in

```sh
python3 finetune.py
python3 ask.py --tuned "What is the restocking fee on an opened item?"
python3 quiz.py tuned
```

### Then a policy changes

```sh
grep restocking docs/returns.md
python3 index.py
python3 ask.py --rag "What is the restocking fee on an opened item?"
python3 ask.py --tuned "What is the restocking fee on an opened item?"
python3 ask.py --rag "Do you ship to Canada?"
python3 ask.py --tuned "Do you ship to Canada?"
```

### What each one is for

```sh
python3 ask.py --tuned --rag "What is the restocking fee on an opened item?"
python3 quiz.py both
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
