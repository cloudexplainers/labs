# Steady traffic for your app, standing in for real users: about five requests a second.
import random
import time
import urllib.request

while True:
    path = random.choices(["/", f"/search?q={random.randint(1, 999)}", "/favicon.ico"], weights=[5, 4, 1])[0]
    try:
        urllib.request.urlopen("http://app:8000" + path, timeout=5).read()
    except Exception:
        pass
    time.sleep(0.2)
