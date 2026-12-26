"""One dictionary page, opened in a clean Chromium on the lab laptop: which addresses (host names) does it ask for? (P269)
lab/in.sh laptop python3 lab/word.py <out.json> [shot.png]. Same rule every run: load, wait 15 s, scroll a little, wait 5 s, stop."""
import json, os, sys, time
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
os.environ["DISPLAY"] = ":19"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium", headless=False, args=["--disable-quic"])
    c = b.new_context(viewport={"width": 1280, "height": 720}); g = c.new_page(); names, fail, order = {}, {}, []
    host = lambda r: urlparse(r.url).hostname if r.url.startswith("http") else None
    def req(r):
        h = host(r)
        if h: names[h] = names.get(h, 0) + 1; order.append([round(time.time() - t, 2), h]) if names[h] == 1 else None
    def bad(r):
        h = host(r)
        if h: fail.setdefault(h, r.failure)
    t = time.time(); g.on("request", req); g.on("requestfailed", bad)
    cdp = c.new_cdp_session(g); cdp.send("Network.enable"); size = [0]; cdp.on("Network.loadingFinished", lambda e: size.__setitem__(0, size[0] + e["encodedDataLength"]))
    g.goto("https://www.merriam-webster.com/dictionary/hole", wait_until="domcontentloaded", timeout=40000)
    g.wait_for_timeout(15000); g.mouse.wheel(0, 500); g.wait_for_timeout(5000)
    if len(sys.argv) > 2: g.screenshot(path=sys.argv[2])
    json.dump({"title": g.title(), "names": len(names), "requests": sum(names.values()), "mb": round(size[0] / 1e6, 2), "refused": sorted(h for h, f in fail.items() if "REFUSED" in (f or "")), "order": order}, open(sys.argv[1], "w"), indent=1)
    print(len(names), "names", sum(names.values()), "requests", round(size[0] / 1e6, 1), "MB", len([1 for f in fail.values() if "REFUSED" in (f or "")]), "refused", g.title()[:40]); b.close()
