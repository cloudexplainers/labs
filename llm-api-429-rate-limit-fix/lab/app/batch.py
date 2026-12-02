import os
import requests

URL, KEY, MODEL = os.environ["API_URL"], os.environ["API_KEY"], os.environ["MODEL"]
tickets = open("tickets.txt").read().splitlines()

# All twelve tickets in one request: one numbered list in, one numbered list out.
prompt = "Summarise each support ticket in five words. One line per ticket, same numbers.\n"
prompt += "\n".join(f"{n}. {t}" for n, t in enumerate(tickets, 1))
r = requests.post(URL, headers={"Authorization": f"Bearer {KEY}"}, timeout=60, json={
    "model": MODEL,
    "messages": [{"role": "user", "content": prompt}],
})
print(r.status_code, r.reason)
print(r.json()["choices"][0]["message"]["content"].strip())
print(f"{len(tickets)} tickets, 1 request")
