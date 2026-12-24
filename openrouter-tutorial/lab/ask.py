import os
from openai import OpenAI

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)

MODEL = "nvidia/nemotron-3.5-lightning:free"

reply = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "In one sentence: what is an API?"}],
)

print(reply.choices[0].message.content)
print("model:", reply.model)
print("cost: $" + str(reply.usage.cost))
