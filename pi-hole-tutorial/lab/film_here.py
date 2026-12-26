"""Runs scripts/record_clip.py with this machine's own Chromium (the one Playwright would download isn't there)."""
import os, runpy, sys
from pathlib import Path
from playwright.sync_api import Browser, BrowserType
os.environ["DISPLAY"] = ":19"          # an ordinary window on a virtual screen (Xvfb :19 -screen 0 2700x1900x24)
real = BrowserType.launch
BrowserType.launch = lambda self, **kw: real(self, executable_path="/opt/pw-browsers/chromium", **{**kw, "headless": False, "args": [*kw.get("args", []), "--disable-quic", "--disable-site-isolation-trials", "--disable-features=IsolateOrigins,site-per-process"]})
new = Browser.new_context
def context(self, **kw):        # a link that asks for a new tab opens in the filmed one, so the recording follows it
    c = new(self, **kw)
    c.add_init_script("addEventListener('click', e => { const a = e.target.closest && e.target.closest('a[target]'); if (a) a.removeAttribute('target') }, true)")
    return c
Browser.new_context = context
script = str(Path(__file__).resolve().parents[4] / "scripts" / "record_clip.py")
sys.argv[0] = script; runpy.run_path(script, run_name="__main__")
