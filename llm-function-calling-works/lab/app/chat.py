#!/usr/bin/env python3
"""ask: send a question to the model, and run any function it asks for."""
import json
import sys
import textwrap
import time
import urllib.request

import tools

URL = "http://ollama:11434/v1/chat/completions"
MODEL = "llama3.2:3b"
SYSTEM = "You are a helpful assistant on a Linux server. Answer in one or two short sentences."
FUNCTIONS = {
    "get_disk_usage": tools.get_disk_usage,
    "get_memory_usage": tools.get_memory_usage,
}
TOOL_SETS = {
    "none": [],
    "disk": [tools.DISK_TOOL],
    "disk,memory": [tools.DISK_TOOL, tools.MEMORY_TOOL],
}
MAX_ROUNDS = 5


def ask_model(messages, tool_list):
    body = {"model": MODEL, "messages": messages, "temperature": 0, "seed": 42}
    if tool_list:
        body["tools"] = tool_list
    request = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(request))


def run_tool(call):
    name = call["function"]["name"]
    args = json.loads(call["function"]["arguments"] or "{}")
    if name not in FUNCTIONS:
        return {"error": f"there is no tool called {name}"}
    try:
        result = FUNCTIONS[name](**args)
    except Exception as e:
        result = {"error": str(e)}
    with open("/home/dev/app/tools.log", "a") as log:
        log.write(f"{time.strftime('%H:%M:%S')} ran {name} {json.dumps(args)}\n")
    return result


def main():
    args = sys.argv[1:]
    tool_list = TOOL_SETS["disk"]
    if args[0] == "--tools":
        tool_list = TOOL_SETS[args[1]]
        args = args[2:]
    question = " ".join(args)
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": question},
    ]
    for n in range(1, MAX_ROUNDS + 1):
        names = ", ".join(t["function"]["name"] for t in tool_list) or "none"
        print(f"-> request {n}: {len(messages)} messages, tools: {names}")
        start = time.time()
        reply = ask_model(messages, tool_list)
        choice = reply["choices"][0]
        message = choice["message"]
        tokens = reply["usage"]["prompt_tokens"]
        print(f"<- reply {n}: {choice['finish_reason']} ({tokens} tokens in, {time.time() - start:.1f} s)")
        calls = message.get("tool_calls") or []
        if not calls:
            lines = ("answer: " + message["content"].strip()).split("\n")
            for k, line in enumerate(lines):
                print(textwrap.fill(line, 72, initial_indent="" if k == 0 else "  ", subsequent_indent="  ") or "")
            return
        messages.append(message)
        for call in calls:
            print(f"   tool call: {call['function']['name']} {call['function']['arguments']}")
            result = run_tool(call)
            print(f"   result: {json.dumps(result)}")
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result)})
    print(f"stopped after {MAX_ROUNDS} rounds")


main()
