"""20 workers send one request each at the same moment, and retry on 429 with no Retry-After to read.

    python workers.py same     every worker waits exactly 1 s, then 2 s, then 4 s ... (they all come back together)
    python workers.py jitter   every worker waits a random time up to 1 s, then up to 2 s, then up to 4 s ...
"""
import os
import random
import sys
import threading
import time
import requests

URL, KEY, MODEL = os.environ["API_URL"], os.environ["API_KEY"], os.environ["MODEL"]
MODE, WORKERS = sys.argv[1], 20
lock, refused, finished = threading.Lock(), [0], []
start = time.time()


def worker(n):
    for attempt in range(10):
        r = requests.post(URL, headers={"Authorization": f"Bearer {KEY}"}, timeout=60, json={
            "model": MODEL, "messages": [{"role": "user", "content": f"ticket {n}"}]})
        if r.status_code != 429:
            with lock:
                finished.append(time.time() - start)
            return
        with lock:
            refused[0] += 1
        wait = min(8, 2 ** attempt)
        time.sleep(wait if MODE == "same" else random.uniform(0, wait))


threads = [threading.Thread(target=worker, args=(n,)) for n in range(WORKERS)]
[t.start() for t in threads]
[t.join() for t in threads]
print(f"{len(finished)} of {WORKERS} workers answered, last one after {max(finished):.1f} s")
print(f"requests refused with 429: {refused[0]}")
