#!/usr/bin/env python3
"""crowd: N customers text at the same moment; how fast does each one get an answer, and the company in total?

crowd --cpu 8     eight questions at once, the model on the processor
crowd --gpu 8     the same eight questions, the model on the graphics card

Ollama serves up to OLLAMA_NUM_PARALLEL requests side by side (8 in this lab). Each question is short (no company
page), so this measures writing, not reading. Standard library only.
"""
import json, os, sys, threading, time, urllib.request

HOST = os.environ.get("OLLAMA_HOST_URL", "http://127.0.0.1:11434")
MODEL = os.environ.get("MODEL", "llama3.1:8b")
QUESTIONS = ["Do you fix leaks?", "Are you open Sundays?", "How much is gutter cleaning?", "Do you do slate roofs?",
             "Do you take cash?", "Is the inspection free?", "Who does skylights?", "Do seniors get a discount?",
             "Do I need to be home?", "Do you work in the rain?", "Do you do chimneys?", "Can I cancel tomorrow?",
             "How long is the warranty?", "Do you do solar panels?", "Can you tarp my roof tonight?",
             "Do you do flat roofs?"]


def unload():
    """Unload the model and wait until Ollama has really let it go (and freed the card), so the next load is clean."""
    post("/api/generate", {"model": MODEL, "keep_alive": 0})
    for _ in range(120):
        with urllib.request.urlopen(HOST + "/api/ps", timeout=30) as r:
            if not json.loads(r.read()).get("models"):
                break
        time.sleep(0.5)
    time.sleep(3)


def post(path, body):
    req = urllib.request.Request(HOST + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=3600) as r:
        return json.loads(r.read())


def main(argv):
    if len(argv) != 2 or argv[0] not in ("--cpu", "--gpu"):
        sys.exit(__doc__)
    n, layers = int(argv[1]), (0 if argv[0] == "--cpu" else None)
    opts = {"temperature": 0, "seed": 42, "num_predict": 60, "num_ctx": 4096}
    if layers is not None:
        opts["num_gpu"] = layers
    unload()
    post("/api/generate", {"model": MODEL, "prompt": "", "options": opts, "keep_alive": "30m"})
    results = [None] * n

    def one(i):
        t = time.time()
        r = post("/api/generate", {"model": MODEL, "prompt": QUESTIONS[i % len(QUESTIONS)], "stream": False,
                                   "options": opts, "keep_alive": "30m"})
        results[i] = (r["eval_count"], time.time() - t)

    start = time.time()
    threads = [threading.Thread(target=one, args=(i,)) for i in range(n)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    wall = time.time() - start
    tokens = sum(r[0] for r in results)
    each = sum(r[0] / r[1] for r in results) / n
    who = "1 customer" if n == 1 else f"{n} customers at once"
    print(f"{who} on the {'processor' if layers == 0 else 'graphics card'}")
    print(f"each customer  {each:6.1f} tokens/s")
    print(f"all together   {tokens / wall:6.1f} tokens/s")
    print(f"last answer after {wall:.1f} s")
    log = os.environ.get("ASK_LOG")
    if log:
        with open(log, "a") as f:
            f.write(json.dumps({"mode": "crowd" + argv[0], "n": n, "tokens": tokens, "wall_s": wall,
                                "each_tps": each, "results": results}) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
