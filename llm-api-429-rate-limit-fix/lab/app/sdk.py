import os
from openai import OpenAI

client = OpenAI(base_url=os.environ["API_BASE"], api_key=os.environ["API_KEY"])
try:
    reply = client.chat.completions.create(model=os.environ["MODEL"], messages=[
        {"role": "user", "content": "Summarise in five words: I was charged twice for November."}])
    print(reply.choices[0].message.content)
except Exception as e:
    print(type(e).__name__, getattr(e, "status_code", ""))
