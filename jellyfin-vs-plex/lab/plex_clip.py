#!/usr/bin/env python3
"""scripts/record_clip.py's walkthrough recorder for the signed-in Plex web app, with the account hidden.
  python3 plex_clip.py <lab folder> <record_clip arguments...>          (run from the synced repo folder on the lab machine)
The sign-in is read from the lab server and lives in memory only: never on the command line, in a log, in clips.json or in the track file.
The style that hides the account badge is put back whenever the page drops it, and the recorder stops if a name or email shows.
"""
import importlib.util, json, os, sys
from pathlib import Path
from playwright.sync_api import Browser

repo, lab = Path.cwd(), Path(sys.argv[1]).expanduser().resolve()
src = Path(__file__).with_name("signed.py").read_text().replace("run(sys.argv[1])", "")
os.chdir(lab)                                   # signed.py keeps its name list here
S = {"__name__": "signed"}
exec(compile(src, "signed.py", "exec"), S)
TOK, NAMES = S["account"]()
os.chdir(repo)

HIDE = '[class*="NavBarAccountMenu"], [class*="vatar"], img[src*="/users/"] {visibility:hidden!important}'
KEEP = """(() => { const add = () => { const h = document.head; if (h && !document.getElementById('lab-hide')) {
  const s = document.createElement('style'); s.id = 'lab-hide'; s.textContent = %s; h.appendChild(s); } };
  add(); new MutationObserver(add).observe(document, {childList: true, subtree: true}); })()""" % json.dumps(HIDE)

plain = Browser.new_context


def new_context(self, **kw):
    c = plain(self, **kw)
    c.add_init_script("if (location.port === '32400') localStorage.setItem('myPlexAccessToken', %s)" % json.dumps(TOK))
    c.add_init_script(KEEP)
    c.add_init_script("document.addEventListener('DOMContentLoaded', () => (%s)(%s))" % (S["MASK"], json.dumps(NAMES)))
    return c


Browser.new_context = new_context
spec = importlib.util.spec_from_file_location("record_clip", repo / "scripts/record_clip.py")
R = importlib.util.module_from_spec(spec)
sys.modules["record_clip"] = R
spec.loader.exec_module(R)
check = R.check_pii_text


def check_names(text, *, context="input"):
    found = check(text, context=context)
    if TOK in text or any(n.lower() in text.lower() for n in NAMES):
        found.append({"kind": "account", "message": f"account details showing: {context}"})
    return found


R.check_pii_text = check_names
sys.exit(R.main(sys.argv[2:]))
