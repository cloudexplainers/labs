"""Opens popular home pages in a clean Chromium on the lab laptop and counts what each asks for (P269).
lab/in.sh laptop python3 lab/sites.py <out.json> [shots dir]. Same rule every run: load, wait 12 s, scroll twice, wait 3 s, stop."""
import asyncio, json, os, sys, time
from urllib.parse import urlparse
from playwright.async_api import async_playwright
SITES = "speedtest.net weather.com espn.com independent.co.uk nypost.com dailymail.co.uk merriam-webster.com howstuffworks.com".split()

async def one(b, s, sem, shots):
    async with sem:
        c = await b.new_context(viewport={"width": 1280, "height": 720})
        p = await c.new_page(); cdp = await c.new_cdp_session(p); await cdp.send("Network.enable")
        hosts, failed, n, size = {}, {}, 0, 0
        def req(e):
            nonlocal n
            u = urlparse(e["request"]["url"])
            if u.scheme in ("http", "https"): n += 1; hosts[u.hostname] = hosts.get(u.hostname, 0) + 1; ids[e["requestId"]] = u.hostname
        def done(e):
            nonlocal size; size += e["encodedDataLength"]
        def fail(e): failed.setdefault(e["errorText"], {}); h = ids.get(e["requestId"]); failed[e["errorText"]][h] = failed[e["errorText"]].get(h, 0) + 1
        ids = {}; cdp.on("Network.requestWillBeSent", req); cdp.on("Network.loadingFinished", done); cdp.on("Network.loadingFailed", fail)
        t = time.time(); err = None
        try: await p.goto(f"https://www.{s}/", wait_until="domcontentloaded", timeout=30000)
        except Exception as e: err = str(e)[:150]
        await asyncio.sleep(12)
        for _ in range(2): await p.mouse.wheel(0, 700); await asyncio.sleep(1.5)
        if shots: await p.evaluate("scrollTo(0,0)"); await p.screenshot(path=f"{shots}/{s}.jpg", type="jpeg", quality=60)
        title = await p.title(); await c.close()
        return {"site": s, "title": title, "hosts": len(hosts), "requests": n, "mb": round(size / 1e6, 2), "failed": failed, "names": sorted(hosts), "error": err}

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/opt/pw-browsers/chromium", headless=False, env={**os.environ, "DISPLAY": ":19"}, args=["--disable-quic"])
        sem = asyncio.Semaphore(3)
        r = await asyncio.gather(*[one(b, s, sem, sys.argv[2] if len(sys.argv) > 2 else None) for s in SITES])
        json.dump(r, open(sys.argv[1], "w"), indent=1)
        for x in r: print(f'{x["site"]:20} hosts {x["hosts"]:4} requests {x["requests"]:5} {x["mb"]:6} MB', {k: sum(v.values()) for k, v in x["failed"].items()}, x["title"][:40], x["error"] or "")
asyncio.run(main())
