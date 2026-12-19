#!/usr/bin/env python3
"""A tiny chat app. The model keeps nothing between requests, so the whole chat lives here, in `messages`."""
import argparse
import json
import os
import urllib.request

from tokens import count, render

URL = os.environ.get("OLLAMA_URL", "http://ollama:11434") + "/api/chat"
MODEL = "llama3.2:3b"


def send(messages, text, ctx):
    messages.append({"role": "user", "content": text})
    reply = post({
        "model": MODEL,
        "messages": messages,          # the whole chat, every time
        "options": {"num_ctx": ctx, "temperature": 0, "seed": 42},
    })
    messages.append(reply["message"])
    return reply


def post(body):
    data = json.dumps({**body, "stream": False}).encode()
    request = urllib.request.Request(URL, data, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=900) as r:
        return json.load(r)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--play", help="a file of your messages, split by -- lines: play the whole chat")
    p.add_argument("--save", help="write the chat to this file")
    p.add_argument("--open", help="carry on a saved chat")
    p.add_argument("--upto", type=int, help="with --open: only its first N turns")
    p.add_argument("--system", help="a file with standing rules, sent as the system message")
    p.add_argument("--ctx", type=int, default=4096, help="the context window, in tokens")
    p.add_argument("message", nargs="?")
    a = p.parse_args()

    messages = json.load(open(a.open)) if a.open else []
    if a.upto:
        messages = messages[:2 * a.upto]
    if a.system:
        messages.insert(0, {"role": "system", "content": open(a.system).read().strip()})

    if a.play:
        print("turn  you typed   app sent  model read")
        for turn, text in enumerate(open(a.play).read().strip().split("\n--\n"), 1):
            typed, sent = count(text), None
            reply = send(messages, text, a.ctx)
            sent = count(render(messages[:-1]))
            print(f"{turn:>4}  {typed:>9,}  {sent:>9,}  {reply['prompt_eval_count']:>10,}", flush=True)
    if a.message:
        reply = send(messages, a.message, a.ctx)
        print(reply["message"]["content"].strip())
        print(f"\n(app sent {count(render(messages[:-1])):,} tokens, model read {reply['prompt_eval_count']:,})")
    if a.save:
        json.dump(messages, open(a.save, "w"), indent=1)


if __name__ == "__main__":
    main()
