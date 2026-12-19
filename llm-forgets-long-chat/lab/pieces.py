#!/usr/bin/env python3
"""What fills one request? Adds one piece at a time and asks the model's server how many tokens it read."""
import json

from chat import MODEL, post

chat = json.load(open("chat.json"))[:54]                      # 27 turns
question = {"role": "user", "content": "Write the Python line that connects to our database."}
system = {"role": "system", "content": open("rules.txt").read().strip()}
tools = json.load(open("tools.json"))


def read(messages, **extra):
    r = post({"model": MODEL, "messages": messages, "options": {"num_ctx": 16384, "temperature": 0, "seed": 42}, **extra})
    return r["prompt_eval_count"], r["eval_count"]


new, _ = read([question])
rules, _ = read([system, question])
turns, reply = read([system] + chat + [question])
with_tools, _ = read([system, question], tools=tools)
mine = [m for m in chat if m["role"] == "user"]
yours, _ = read([system] + mine + [question])
rows = [("rules (system message)", rules - new), ("4 tool descriptions", with_tools - rules), ("27 turns: your side", yours - rules),
        ("27 turns: the AI's side", turns - yours), ("your new message", new), ("the reply", reply)]
for name, n in rows:
    print(f"{name:<26}{n:>7,}")
print(f"{'total':<26}{sum(n for _, n in rows):>7,}")
