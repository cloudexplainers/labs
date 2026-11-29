#!/usr/bin/env python3
"""ask: send one customer text to the text helper and time the two halves of the answer.

ask --cpu "question"      the whole model on the processor (Ollama num_gpu 0)
ask --gpu "question"      Ollama's default: every layer on the graphics card
ask --layers N "question" only N of the model's layers on the graphics card

The helper reads company.md (the company's page) before every question. The model is unloaded first, so no earlier
question is remembered and every run reads the whole page again. Standard library only.
"""
import json, os, sys, time, textwrap, urllib.request

HOST = os.environ.get("OLLAMA_HOST_URL", "http://127.0.0.1:11434")
MODEL = os.environ.get("MODEL", "llama3.1:8b")
WIDTH = int(os.environ.get("WIDTH", "44"))
SHOP = open(os.path.join(os.path.dirname(os.path.realpath(__file__)), "company.md")).read()
SYSTEM = ("You are the text helper for a roofing company. Answer the customer's text in two or three short "
          "sentences, using only this page:\n\n" + SHOP)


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


def run(question, gpu_layers, predict=120):
    unload()                                                         # nothing cached from before
    opts = {"temperature": 0, "seed": 42, "num_predict": predict, "num_ctx": 4096}
    if gpu_layers is not None:                     # --gpu leaves it to Ollama, which puts every layer on the card
        opts["num_gpu"] = gpu_layers
    post("/api/generate", {"model": MODEL, "prompt": "", "options": opts, "keep_alive": "30m"})   # load it
    return post("/api/generate", {"model": MODEL, "system": SYSTEM, "prompt": question, "stream": False,
                                  "options": opts, "keep_alive": "30m"})


def main(argv):
    if len(argv) < 2 or argv[0] not in ("--cpu", "--gpu", "--layers"):
        sys.exit(__doc__)
    if argv[0] == "--layers":
        layers, question = int(argv[1]), " ".join(argv[2:])
    else:
        layers, question = (0 if argv[0] == "--cpu" else None), " ".join(argv[1:])
    r = run(question, layers)
    for para in r["response"].strip().split("\n"):
        print(textwrap.fill(para, WIDTH) if para.strip() else "")
    pn, pd = r["prompt_eval_count"], r["prompt_eval_duration"] / 1e9
    en, ed = r["eval_count"], r["eval_duration"] / 1e9
    print("-" * min(WIDTH, 40))
    print(f"read   {pn:>5,} tokens {pd:6.1f} s {pn / pd:6.0f}/s")
    print(f"wrote  {en:>5,} tokens {ed:6.1f} s {en / ed:6.1f}/s")
    print(f"first word after {pd:.1f} s, done after {pd + ed:.1f} s")
    log = os.environ.get("ASK_LOG")
    if log:
        with open(log, "a") as f:
            f.write(json.dumps({"mode": argv[0], "layers": layers, "question": question, "prompt_tokens": pn,
                                "prompt_s": pd, "reply_tokens": en, "reply_s": ed, "response": r["response"]}) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
