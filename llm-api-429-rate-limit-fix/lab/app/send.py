import os
import requests

URL, KEY, MODEL = os.environ["API_URL"], os.environ["API_KEY"], os.environ["MODEL"]
tickets = open("tickets.txt").read().splitlines()


def ask(text):
    return requests.post(URL, headers={"Authorization": f"Bearer {KEY}"}, timeout=60, json={
        "model": MODEL,
        "messages": [{"role": "user", "content": "Summarise in five words: " + text}],
    })


done = 0
for n, ticket in enumerate(tickets, 1):
    r = ask(ticket)
    print(n, r.status_code, r.reason)
    done += r.ok
print(f"summarised {done} of {len(tickets)} tickets")
