#!/usr/bin/env python3
"""Opens every game a model wrote and plays it: does it load without errors, does the penguin move, does the score go up, does it end at 30 s, does Play again work?"""
import json, pathlib, re, sys
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).parent; G = HERE / "games"; G.mkdir(exist_ok=True); rows = []
PART = sys.argv[1] if len(sys.argv) > 1 else ""   # "chatgpt" or "claude": check one side only, so both can run at once
with sync_playwright() as p:
    br = p.chromium.launch()
    for l in (HERE / "results/game.jsonl").read_text().splitlines():
        r = json.loads(l)
        if "error" in r or (PART and r["who"] != PART): continue
        name = f"{r['tier']}-{r['who']}-{r['run']}"; html = re.sub(r"^\s*```(?:html)?\s*|\s*```\s*$", "", r["text"].strip()); (G / f"{name}.html").write_text(html)
        pg = br.new_page(viewport={"width": 960, "height": 720}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
        pg.goto((G / f"{name}.html").as_uri()); pg.wait_for_timeout(600); pg.screenshot(path=str(G / f"{name}-start.png"))
        btn = pg.locator("button:visible"); started = None
        if btn.count(): started = btn.first.inner_text(); btn.first.click()
        first = pg.inner_text("body"); mid = None
        for i in range(46):
            pg.keyboard.down("ArrowLeft" if i % 4 < 2 else "ArrowRight"); pg.wait_for_timeout(750); pg.keyboard.up("ArrowLeft" if i % 4 < 2 else "ArrowRight")
            if i == 16: mid = pg.inner_text("body"); pg.screenshot(path=str(G / f"{name}-mid.png"))
        end = pg.inner_text("body"); pg.screenshot(path=str(G / f"{name}-end.png")); again = pg.get_by_text(re.compile("play again", re.I)); vis = again.count() > 0 and again.first.is_visible()
        rows.append({"game": name, "errors": errs, "start_button": started, "text_start": first[:200], "text_mid": (mid or "")[:200], "text_end": end[:300], "play_again_visible": vis, "lines": html.count("\n") + 1, "canvas": "<canvas" in html})
        print(json.dumps(rows[-1])[:500], flush=True); pg.close()
    br.close()
(HERE / f"results/games_checked{'-' + PART if PART else ''}.json").write_text(json.dumps(rows, indent=1))
