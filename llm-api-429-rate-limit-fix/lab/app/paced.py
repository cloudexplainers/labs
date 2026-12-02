import os
import time
import requests

URL, KEY, MODEL = os.environ["API_URL"], os.environ["API_KEY"], os.environ["MODEL"]
EVERY = float(os.environ.get("EVERY", "1"))  # seconds between requests: stay just under the limit
tickets = open("tickets.txt").read().splitlines()


def ask(text):
    return requests.post(URL, headers={"Authorization": f"Bearer {KEY}"}, timeout=60, json={
        "model": MODEL,
        "messages": [{"role": "user", "content": "Summarise in five words: " + text}],
    })


start, done = time.time(), 0
for n, ticket in enumerate(tickets, 1):
    began = time.time()
    r = ask(ticket)
    print(n, r.status_code, r.reason)
    done += r.ok
    time.sleep(max(0, EVERY - (time.time() - began)))
print(f"summarised {done} of {len(tickets)} tickets in {time.time() - start:.0f} s")
