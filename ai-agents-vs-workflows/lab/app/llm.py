"""One function that sends messages to the local model (Ollama) and counts every call, token and second."""
import json
import os
import time
import urllib.request

URL = os.environ.get("OLLAMA_URL", "http://ollama:11434") + "/api/chat"
MODEL = os.environ.get("MODEL", "llama3.2:3b")
THINK = os.environ.get("THINK")     # for reasoning models: low, medium or high


class Meter:
    """Counts what one ticket cost: model calls, tokens in and out, and seconds of waiting."""

    def __init__(self):
        self.calls, self.tokens_in, self.tokens_out, self.seconds = 0, 0, 0, 0.0

    @property
    def tokens(self):
        return self.tokens_in + self.tokens_out


def chat(meter, messages, tools=None, schema=None):
    body = {"model": MODEL, "messages": messages, "stream": False, "options": {"temperature": 0, "seed": 42}}
    if THINK:
        body["think"] = THINK
    if tools:
        body["tools"] = tools
    if schema:
        body["format"] = schema      # structured output: the reply must match this JSON schema
    request = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    start = time.time()
    reply = json.load(urllib.request.urlopen(request, timeout=900))
    meter.seconds += time.time() - start
    meter.calls += 1
    meter.tokens_in += reply.get("prompt_eval_count", 0)
    meter.tokens_out += reply.get("eval_count", 0)
    return reply["message"]
