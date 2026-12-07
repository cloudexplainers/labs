"""race.py: the same model file, the same prompt, the same laptop, through Ollama and LM Studio in turn.

Each round loads one app's copy of the model, sends one warm-up request, then times three answers (streamed, so the
clock starts at the first token and stops at the last); the app's model is then unloaded, so only one model is ever
in memory. Both apps are asked through their OpenAI-style API with the same request: temperature 0, seed 42, at most
200 tokens. Speed = (answer tokens - 1) / seconds from the first token to the last, the same sum for both.
  python3 race.py            three rounds, Ollama then LM Studio, LM Studio loaded with its own default settings
  python3 race.py --lms-only three rounds of LM Studio only, on whatever model is loaded in it now
"""
import statistics
import subprocess
import sys
import time

from openai import OpenAI

PROMPT = "Explain what a web server does, in about 150 words."
OLLAMA = ("Ollama", "http://localhost:11434/v1", "llama3.2:3b")
LMS = ("LM Studio", "http://localhost:1234/v1", "llama3.2-3b")


def speed(url, model):
    client = OpenAI(base_url=url, api_key="local")
    first = n = None
    usage = None
    for ch in client.chat.completions.create(model=model, messages=[{"role": "user", "content": PROMPT}],
                                             temperature=0, seed=42, max_tokens=200, stream=True,
                                             stream_options={"include_usage": True}):
        if ch.choices and ch.choices[0].delta.content and first is None:
            first = time.time()
        if ch.usage:
            usage = ch.usage
    end = time.time()
    return (usage.completion_tokens - 1) / (end - first)


def runs(app):
    name, url, model = app
    speed(url, model)                                   # warm-up: the model loads, its first answer isn't timed
    return [speed(url, model) for _ in range(3)]


def quiet(cmd):
    subprocess.run(cmd, shell=True, capture_output=True)


lms_only = "--lms-only" in sys.argv
if not lms_only:
    quiet("lms unload --all")                         # start with nothing loaded in LM Studio
print("Same file, same prompt: tokens per second, 3 answers a round")
res = {"Ollama": [], "LM Studio": []}
for r in range(1, 4):
    line = f"round {r}  "
    if not lms_only:
        res["Ollama"] += (o := runs(OLLAMA))
        quiet("ollama stop llama3.2:3b")
        line += "Ollama " + " ".join(f"{x:4.1f}" for x in o) + "   "
        quiet("lms load llama3.2-3b -y")
    res["LM Studio"] += (s := runs(LMS))
    if not lms_only:
        quiet("lms unload --all")
    print(line + "LM Studio " + " ".join(f"{x:4.1f}" for x in s), flush=True)
print("median   " + "   ".join(f"{k} {statistics.median(v):.1f}" for k, v in res.items() if v))
