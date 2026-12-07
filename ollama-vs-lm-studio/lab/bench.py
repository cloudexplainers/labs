import sys, time
from openai import OpenAI
name, url, model = sys.argv[1], sys.argv[2], sys.argv[3]
client = OpenAI(base_url=url, api_key="local")
prompt = "Explain what a web server does, in about 150 words."
t0 = time.time(); first = None; n = 0; usage = None
for ch in client.chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}],
                                         temperature=0, seed=42, max_tokens=200, stream=True,
                                         stream_options={"include_usage": True}):
    if ch.choices and ch.choices[0].delta.content:
        if first is None: first = time.time()
        n += 1
    if ch.usage: usage = ch.usage
end = time.time()
toks = usage.completion_tokens if usage else n
print(f"{name}: {toks} tokens, first token after {first - t0:.2f} s, {(toks - 1) / (end - first):.1f} tokens/s (chunks {n})")
