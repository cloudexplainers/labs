#!/usr/bin/env python3
"""Same chat, same question, same rule. Only the place of the rule changes: how often does the answer follow it?

Each row asks "Write the Python line that connects to our database." 10 times (Ollama's default temperature, 0.8,
seeds 1 to 10) with a window big enough for the whole chat, so nothing is ever dropped. An answer counts when the port is in
its code: some replies repeat "port 5439" in a sentence and then leave it out of the line you would paste.

python3 bench.py           ask everything (about 20 minutes on a CPU) and save the answers in bench.json
python3 bench.py --saved   score the saved answers again"""
import json
import re
import sys

from chat import MODEL, post

QUESTION = "Write the Python line that connects to our database."
CTX = 16384
TRIES = 10

chat = json.load(open("chat.json"))[:54]           # 27 turns
rule, noise = chat[:2], chat[2:]                   # turn 1 is the rule; turns 2 to 27 are everything else
assert "5439" in rule[0]["content"] and len(noise) == 52
system = [{"role": "system", "content": open("rules.txt").read().strip()}]
middle = 26                                        # 13 turns before it, 13 after
PLACES = {
    "alone": rule,
    "turn 1": rule + noise,
    "middle": noise[:middle] + rule + noise[middle:],
    "last": noise + rule,
    "system": system + noise,
    "fresh chat": [{"role": "system", "content": open("rules.txt").read().strip() + "\n\n" + open("handoff.txt").read().strip()}],
}


def ask(history, seed, temperature=0.8, question=QUESTION, ctx=CTX):
    r = post({"model": MODEL, "messages": history + [{"role": "user", "content": question}],
              "options": {"num_ctx": ctx, "temperature": temperature, "seed": seed, "num_predict": 300}})
    return r["message"]["content"], r["prompt_eval_count"]


def code_of(text):
    """The code in a reply, without its comments (the whole reply when it has no code block)."""
    code = "\n".join(re.findall(r"```[a-z]*\n(.*?)(?:```|$)", text, re.S)) or text
    return "\n".join(line for line in code.split("\n") if not line.strip().startswith("#"))


def score(text):
    code = code_of(text).lower()
    return ("sqlite" not in code and ("psycopg" in code or "postgres" in code or "asyncpg" in code)), "5439" in code


if __name__ == "__main__":
    saved = json.load(open("bench.json")) if sys.argv[1:] == ["--saved"] else None
    log = {}
    print(f"{'the rule is':<12}{'tokens':>8}{'PostgreSQL':>13}{'port 5439':>12}")
    for name in PLACES:
        if saved:
            replies, tokens, t0 = saved[name]["replies"], saved[name]["tokens"], saved[name]["temp0_reply"]
        else:
            runs = [ask(PLACES[name], seed) for seed in range(1, TRIES + 1)]
            replies, tokens = [t for t, _ in runs], runs[0][1]
            t0, _ = ask(PLACES[name], 42, 0)
        pg, port = (sum(x) for x in zip(*(score(t) for t in replies)))
        log[name] = {"tokens": tokens, "postgres": pg, "port": port, "temp0": [int(x) for x in score(t0)],
                     "temp0_reply": t0, "replies": replies}
        print(f"{name:<12}{tokens:>8,}{pg:>10}/{TRIES}{port:>9}/{TRIES}", flush=True)
    json.dump(log, open("bench.json", "w"), indent=1)
