import os
import random
import time
import requests

URL, KEY, MODEL = os.environ["API_URL"], os.environ["API_KEY"], os.environ["MODEL"]
tickets = open("tickets.txt").read().splitlines()


def ask(text):
    return requests.post(URL, headers={"Authorization": f"Bearer {KEY}"}, timeout=60, json={
        "model": MODEL,
        "messages": [{"role": "user", "content": "Summarise in five words: " + text}],
    })


def ask_with_retry(text, tries=6):
    for attempt in range(tries):
        r = ask(text)
        if r.status_code != 429:
            return r
        if "Retry-After" in r.headers:
            wait = float(r.headers["Retry-After"])
        else:
            wait = 2 ** attempt + random.random()
        print(f"   429: waiting {wait:.1f} s")
        time.sleep(wait)
    raise SystemExit(f"still 429 after {tries} tries: {r.text[:200]}")


start, done = time.time(), 0
for n, ticket in enumerate(tickets, 1):
    r = ask_with_retry(ticket)
    print(n, r.status_code, r.reason)
    done += r.ok
print(f"summarised {done} of {len(tickets)} tickets in {time.time() - start:.0f} s")
