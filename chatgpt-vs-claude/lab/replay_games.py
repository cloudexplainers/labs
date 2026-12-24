#!/usr/bin/env python3
"""Second look at every game: does a held arrow key move the picture, and does Play again start a new round with the score back at 0?"""
import json, pathlib, re, sys
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
G = pathlib.Path(__file__).parent / "games"
def one(f):
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 960, "height": 720}); pg.goto(f.as_uri()); pg.wait_for_timeout(400)
        x = pg.locator("button:visible");
        if x.count(): x.first.click()
        pg.keyboard.down("ArrowLeft"); pg.wait_for_timeout(1500); pg.keyboard.up("ArrowLeft"); pg.screenshot(path=str(G / f"{f.stem}-left.png"))
        pg.keyboard.down("ArrowRight"); pg.wait_for_timeout(1500); pg.keyboard.up("ArrowRight"); pg.screenshot(path=str(G / f"{f.stem}-right.png"))
        ag = pg.get_by_text(re.compile("play again", re.I)).first; ag.wait_for(state="visible", timeout=36000); ag.click(); pg.wait_for_timeout(1200)
        r = {"game": f.stem, "again_hidden_after_click": not ag.is_visible(), "text_after": pg.inner_text("body")[:80]}; pg.screenshot(path=str(G / f"{f.stem}-again.png")); b.close(); return r
with ThreadPoolExecutor(5) as ex: rows = list(ex.map(one, sorted(G.glob("*.html"))))
(G.parent / "results/games_replayed.json").write_text(json.dumps(rows, indent=1)); [print(json.dumps(r)) for r in rows]
