"""Runs scripts/record_clip.py with this machine's own Chromium when CE_BROWSER names one."""
import os, runpy, sys
from pathlib import Path
from playwright.sync_api import BrowserType
if os.environ.get("CE_BROWSER"):
    real = BrowserType.launch
    BrowserType.launch = lambda self, **kw: real(self, executable_path=os.environ["CE_BROWSER"], **kw)
script = str(Path(__file__).resolve().parents[4] / "scripts" / "record_clip.py")
sys.argv[0] = script; runpy.run_path(script, run_name="__main__")
