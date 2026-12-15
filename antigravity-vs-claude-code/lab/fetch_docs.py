#!/usr/bin/env python3
"""Reads the official pages the video quotes into ../docs_text.json ({cmd, url, fetched, out} per page), so every
price and every documentation sentence on screen can be checked against the text the vendor served that day.

Documentation pages come as the Markdown their sites serve; the three pricing pages are HTML, kept as their
visible text, one line per text node. Run: python3 lab/fetch_docs.py"""
import html
import json
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGES = {
    # Antigravity (Google)
    "ag_pricing": "https://antigravity.google/pricing",
    "ag_models": "https://antigravity.google/docs/models.md",
    "ag_agent_settings": "https://antigravity.google/docs/agent-settings.md",
    "ag_rules": "https://antigravity.google/docs/rules.md",
    "ag_browser": "https://antigravity.google/docs/browser.md",
    "ag_surfaces": "https://antigravity.google/docs/learn/choosing-a-surface.md",
    "google_ai_plans": "https://gemini.google/subscriptions/",
    # Claude Code (Anthropic)
    "claude_pricing": "https://claude.com/pricing",
    "cc_memory": "https://code.claude.com/docs/en/memory.md",
    "cc_permission_modes": "https://code.claude.com/docs/en/permission-modes.md",
    "cc_overview": "https://code.claude.com/docs/en/overview.md",
}
# Pages kept only as far as the part the video quotes (the overview's long link list further down holds a blog
# address the repo's key scanner mistakes for a token).
KEEP = {"cc_overview": 2500}
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"


def visible_text(page):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
    return "\n".join(ln.strip() for ln in t.splitlines() if ln.strip())


out = {}
for key, url in PAGES.items():
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body, final = r.read().decode("utf-8", "replace"), r.geturl()
    text = body if url.endswith(".md") else visible_text(body)
    if key in KEEP and len(text) > KEEP[key]:
        text = text[:KEEP[key]].rsplit("\n", 1)[0] + "\n… (the page continues)"
    out[key] = {"cmd": f"(official page) {final}", "url": final.removesuffix(".md"),
                "fetched": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "out": text}
    print(key, final, len(text))
(HERE.parent / "docs_text.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
