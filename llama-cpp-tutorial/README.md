# llama.cpp: Full Tutorial for Beginners

Video: https://youtu.be/7IwCH6heuBQ  
Written version: https://cloudexplainers.com/llama-cpp-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/bill.html`](lab/bill.html)
- [`lab/bill.jpg`](lab/bill.jpg)
- [`lab/names.py`](lab/names.py)
- [`lab/no-internet.sb`](lab/no-internet.sb)
- [`lab/photos/SOURCES.md`](lab/photos/SOURCES.md)
- [`lab/quiz.py`](lab/quiz.py)
- [`lab/quiz/big.json`](lab/quiz/big.json)
- [`lab/quiz/q1.json`](lab/quiz/q1.json)
- [`lab/quiz/q2_0.json`](lab/quiz/q2_0.json)
- [`lab/quiz/q2k-plain.json`](lab/quiz/q2k-plain.json)
- [`lab/quiz/q2k.json`](lab/quiz/q2k.json)
- [`lab/quiz/q3.json`](lab/quiz/q3.json)
- [`lab/quiz/q8.json`](lab/quiz/q8.json)
- [`lab/quiz/small-plain.json`](lab/quiz/small-plain.json)
- [`lab/quiz/small.json`](lab/quiz/small.json)

## Commands, in the order the video runs them

You need llama.cpp (Mac: `brew install llama.cpp`, Windows: `winget install llama.cpp`, Linux: `curl -fsSL https://llama.app/install.sh | sh`) and room for the models: about 3.4 GB for the small one, about 9 GB for the full-size one. This one runs on your own computer, no throwaway machine needed. `big.gguf` is the full-size model: download the file ending in `BF16.gguf` from https://huggingface.co/ggml-org/Qwen3.5-4B-GGUF, name it `big.gguf` and run the commands in that folder. Every smaller file is made from it. To chat from your phone on your home Wi-Fi, run `llama serve -hf ggml-org/Qwen3.5-4B-GGUF -c 8192 --host 0.0.0.0 --api-key pick-your-own` and open `http://YOUR-IP-ADDRESS:9931` on the phone; it isn't encrypted, so never on public Wi-Fi. `lab/quiz/` has the 40 questions with every model's answers, and `lab/names.py` renames the pictures called `IMG_...jpg` in a folder named `photos` while `llama serve` is running, so give it copies.

### Move it in

```sh
brew install llama.cpp
llama version
llama cli -hf ggml-org/Qwen3.5-4B-GGUF:BF16
llama cli -m big.gguf -p "Why is the sky blue? One sentence." -st --temp 0 --reasoning off
```

### The haircut

```sh
llama quantize big.gguf small.gguf Q4_K_M
ls -lhLg big.gguf small.gguf
llama cli -m small.gguf -p "Why is the sky blue? One sentence." -st --temp 0 --reasoning off
llama bench -m small.gguf -p 512 -n 128 -r 3
llama cli -hf ggml-org/Qwen3.5-4B-GGUF -c 8192 -p "Why is the sky blue? One sentence." -st --temp 0 --reasoning off
```

### Put it to work

```sh
cat no-internet.sb
sandbox-exec -f no-internet.sb curl -sS -m 10 https://example.com
sandbox-exec -f no-internet.sb llama cli -hf ggml-org/Qwen3.5-4B-GGUF -p "Why is the sky blue? One sentence." -st --temp 0 --reasoning off
llama cli -m small.gguf -sys "You are a grumpy farmer. Answer in one short sentence." -p "Can you help me write a birthday card?" -st --temp 0 --reasoning off
llama cli -m small.gguf -sys "You are a grumpy farmer. Answer in one short sentence." -p "What is the cloud?" -st --temp 0 --reasoning off
python3 names.py
llama cli -m small.gguf -p "What is today's date? Answer in one sentence." -st --temp 0 --reasoning off
```

### Until it breaks

```sh
llama quantize big.gguf q3.gguf Q3_K_M
llama cli -m q3.gguf -p "Why is the sky blue? One sentence." -st --temp 0 --reasoning off
llama quantize big.gguf q2k.gguf Q2_K
llama cli -m q2k.gguf -p "Why is the sky blue? One sentence." -st --temp 0 --reasoning off
llama quantize big.gguf q2_0.gguf Q2_0
llama cli -m q2_0.gguf -p "Why is the sky blue? One sentence." -st --temp 0 --reasoning off -n 200
llama quantize big.gguf q1.gguf Q1_0
llama cli -m q1.gguf -p "Why is the sky blue? One sentence." -st --temp 0 --reasoning off -n 200
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
