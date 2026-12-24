#!/usr/bin/env python3
"""The signed-in Plex tests, in the lab's own browser. Run on the lab machine, in the lab's folder, after the owner has signed in:
  python3 signed.py home | offline | offline-default | away | jellyfin-offline
offline-default first clears "allowed without sign-in", which this lab sets and a normal Plex install does not.
The sign-in is read from the lab server, used in memory and never written or printed. The account's name, email and picture are replaced on
every page before a frame is kept, and every page's text is checked for them. Pictures go to shots/, results to signed.json.
"""
import json, re, subprocess, sys, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

WEB, SHOTS = "http://localhost:32400", Path("shots")
SHOTS.mkdir(exist_ok=True)


def sh(c):
    return subprocess.run(c, shell=True, capture_output=True, text=True).stdout


def get(url, tok=None):
    r = urllib.request.Request(url, headers={"Accept": "application/json", **({"X-Plex-Token": tok} if tok else {}), "X-Plex-Client-Identifier": "lab1"})
    return json.loads(urllib.request.urlopen(r, timeout=30).read())


def account():
    pref = sh('docker exec plex cat "/config/Library/Application Support/Plex Media Server/Preferences.xml"')
    m = re.search(r'PlexOnlineToken="([^"]+)"', pref)
    if not m:
        sys.exit("the server is not signed in yet")
    try:
        u = get("https://plex.tv/api/v2/user", m[1])
        names = {u.get(k) for k in ("username", "title", "email", "friendlyName", "fullName")}
        Path(".names").write_text(json.dumps(sorted(n for n in names if n)))       # for the masks when the lab is offline; deleted with the lab
    except Exception:
        names = set(json.loads(Path(".names").read_text()))
    return m[1], sorted((n for n in names if n), key=len, reverse=True)


MASK = """(names) => {
  const css = document.createElement('style');
  css.textContent = '[class*="NavBarAccountMenu"] img, [class*="vatar"] img, img[src*="/users/"], img[src*="gravatar"] {visibility:hidden!important} [style*="/users/"],[style*="gravatar"]{background-image:none!important}';
  (document.head || document.documentElement).appendChild(css);
  const fix = (t) => names.reduce((s, n) => s.split(n).join('homelab'), t);
  const walk = (r) => { const w = document.createTreeWalker(r, NodeFilter.SHOW_TEXT); let n; while (n = w.nextNode()) { const f = fix(n.data); if (f !== n.data) n.data = f; }
    if (r.querySelectorAll) r.querySelectorAll('[title],[aria-label],[alt],input').forEach(e => { for (const a of ['title','aria-label','alt','value']) { const v = e.getAttribute(a); if (v && fix(v) !== v) e.setAttribute(a, fix(v)); } }); };
  const go = () => document.body && walk(document.body);
  new MutationObserver(go).observe(document.documentElement, {childList: true, subtree: true, characterData: true}); go();
}"""


class Tab:
    def __init__(self, pw, tok, names, offline=False, size=(1280, 720)):
        self.names = names
        self.b = pw.chromium.launch(args=["--hide-scrollbars"])
        self.c = self.b.new_context(viewport={"width": size[0], "height": size[1]}, device_scale_factor=2)
        if tok:
            self.c.add_init_script("if (location.port === '32400') localStorage.setItem('myPlexAccessToken', %s)" % json.dumps(tok))
        self.c.add_init_script("(%s)(%s)" % (MASK, json.dumps(names)))
        if offline:
            self.c.route("**/*", lambda r: r.continue_() if re.match(r"(https?|wss?)://(localhost|127\.|172\.30\.)", r.request.url) or r.request.url.startswith(("blob:", "data:")) else r.abort())
        self.p = self.c.new_page()

    def go(self, url, wait=7):
        try:
            self.p.goto(url, wait_until="domcontentloaded", timeout=30000)
        except Exception as e:
            print("  goto:", str(e).split("\n")[0][:120])
        self.p.wait_for_timeout(wait * 1000)

    def shot(self, name):
        t = self.p.evaluate("document.body ? document.body.innerText : ''")
        if any(n and n in t for n in self.names):
            sys.exit(f"{name}: the account's name is on the page; nothing was saved")
        self.p.add_style_tag(content='[class*="NavBarAccountMenu"], [class*="vatar"] {visibility:hidden!important}')      # the page drops the early style
        for f in self.p.frames[1:]:
            if any(n and n in f.evaluate("document.body ? document.body.innerText : ''") for n in self.names):
                sys.exit(f"{name}: the account's name is in a frame; nothing was saved")
        self.p.wait_for_timeout(200)
        self.p.screenshot(path=str(SHOTS / f"{name}.png"))
        return re.sub(r"\n\s*\n+", "\n", re.sub(r"https?://\S+", "<address>", t))[:700]

    def tap(self, *texts):
        for t in texts:
            l = self.p.get_by_text(t, exact=False).first
            if l.count():
                try:
                    l.click(timeout=2500)
                    self.p.wait_for_timeout(1500)
                    return t
                except Exception:
                    pass

    def play(self, film):
        mid = get(self.base + "/identity")["MediaContainer"]["machineIdentifier"]
        key = FILM[film]
        self.go(f"{self.base}/web/index.html#!/server/{mid}/details?key=%2Flibrary%2Fmetadata%2F{key}", 6)
        a = self.shot(self.tag + "-film")
        try:
            self.p.locator('[data-testid="preplay-play"]').click(timeout=15000)
        except Exception as e:
            return {"film_page": a, "played": False, "why": str(e).split("\n")[0][:120]}
        self.p.wait_for_timeout(10000)
        b = self.shot(self.tag + "-play")
        v = self.p.evaluate("[...document.querySelectorAll('video')].map(v => [Math.round(v.currentTime*10)/10, v.videoWidth])")
        s = get(self.base + "/status/sessions", TOK)["MediaContainer"].get("Metadata", [])
        return {"film_page": a, "after_play": b, "video": v, "played": any(x[0] > 0.5 for x in v),
                "session": [{k: x.get("Player", {}).get(k) for k in ("local", "relayed", "secure")} | {"location": x.get("Session", {}).get("location")} for x in s]}


TOK, NAMES, FILM = None, [], {}


def films():
    for d in get(WEB + "/library/sections", TOK)["MediaContainer"].get("Directory", []):
        if d["title"] == "Movies":
            for i in get(f"{WEB}/library/sections/{d['key']}/all", TOK)["MediaContainer"].get("Metadata", []):
                FILM[i["title"]] = i["ratingKey"]


def save(k, v):
    f = Path("signed.json")
    d = json.loads(f.read_text()) if f.exists() else {}
    d[k] = v
    s = json.dumps(d, indent=1, ensure_ascii=False)
    assert TOK not in s and not any(n in s for n in NAMES), "account details in the results"
    f.write_text(s)
    print(json.dumps(v, indent=1, ensure_ascii=False))


def allowed(nets):
    """Networks that may use Plex without signing in."""
    for i in range(6):
        try:
            return urllib.request.urlopen(urllib.request.Request(f"{WEB}/:/prefs?allowedNetworks={nets}", method="PUT", headers={"X-Plex-Token": TOK}), timeout=20)
        except Exception:
            time.sleep(5)
    sys.exit("could not change allowedNetworks")


def run(kind):
    global TOK, NAMES
    TOK, NAMES = account()
    films()
    net = sh("docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' plex").split()
    wan = next(n for n in net if n.endswith("wan"))
    res = {}
    with sync_playwright() as pw:
        if kind == "home":
            t = Tab(pw, TOK, NAMES); t.tag, t.base = "home", WEB
            t.go(WEB + "/web", 12)
            res["first"] = t.shot("home-1")
            for i in range(2, 6):
                if not t.tap("Not Now", "Maybe later", "Got It", "Finish Setup", "Next", "Done", "Skip"):
                    break
                res[f"step{i}"] = t.shot(f"home-{i}")
            res["play"] = t.play("Sintel")
        if kind.startswith("offline"):
            strict, pre = kind == "offline-default", "offd" if kind == "offline-default" else "off"
            if strict:
                allowed("")
            sh(f"docker network disconnect {wan} plex; docker network disconnect {wan} jellyfin")
            try:
                time.sleep(20)
                res["internet"] = sh("docker exec plex curl -s -m 5 -o /dev/null -w '%{http_code}' https://plex.tv") or "no answer"
                base = "http://172.30.0.20:32400"                      # the home network's own address, still there
                for tag, tok in ((pre + "-signed", TOK), (pre + "-new", None)):
                    t = Tab(pw, tok, NAMES, offline=True); t.tag, t.base = tag, base
                    t.go(base + "/web", 15)
                    res[tag] = {"first": t.shot(tag + "-1")}
                    t.tap("Finish Setup")                               # a one-time page that hides everything behind it
                    t.p.wait_for_timeout(4000)
                    res[tag]["home"] = t.shot(tag + "-2")
                    res[tag]["play"] = t.play("Sintel")
            finally:
                sh(f"docker network connect {wan} plex; docker network connect {wan} jellyfin")
                if strict:
                    time.sleep(5)
                    allowed("192.168.0.0%2F16%2C172.16.0.0%2F12")
        if kind == "jellyfin-offline":
            jnet = sh("docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' jellyfin").split()
            jwan = next(n for n in jnet if n.endswith("wan"))
            sh(f"docker network disconnect {jwan} jellyfin")
            try:
                time.sleep(5)
                res["internet"] = sh("docker exec jellyfin curl -s -m 5 -o /dev/null -w '%{http_code}' https://repo.jellyfin.org") or "no answer"
                base = "http://172.30.0.10:8096"                       # the home network's own address, still there
                t = Tab(pw, None, NAMES, offline=True)
                t.go(base + "/web/", 6)
                if not t.p.locator("#txtManualName:visible").count():
                    t.tap("Manual Login")
                t.p.locator("#txtManualName:visible").fill("home")
                t.p.locator("#txtManualPassword:visible").fill("lab")
                t.p.locator("#txtManualPassword:visible").press("Enter")
                t.p.wait_for_timeout(6000)
                res["home"] = t.shot("jf-off-home")
                t.p.locator("text=Sintel >> visible=true").first.click(timeout=10000)
                t.p.wait_for_timeout(3000)
                res["film_page"] = t.shot("jf-off-film")
                t.p.locator("button.btnPlay:visible, button[title='Play']:visible").first.click(timeout=10000)
                t.p.wait_for_timeout(11000)
                t.shot("jf-off-play")
                res["video"] = t.p.evaluate("[...document.querySelectorAll('video')].map(v => [Math.round(v.currentTime*10)/10, v.videoWidth])")
                res["played"] = any(x[0] > 0.5 for x in res["video"])
            finally:
                sh(f"docker network connect {jwan} jellyfin")
        if kind == "away":
            # Tell Plex which network is home (not the one this browser comes from), so this browser counts as "away".
            req = urllib.request.Request(f"{WEB}/:/prefs?LanNetworksBandwidth=10.9.9.0%2F24&allowedNetworks=", method="PUT", headers={"X-Plex-Token": TOK})
            urllib.request.urlopen(req, timeout=20)
            try:
                t = Tab(pw, TOK, NAMES); t.tag, t.base = "away", WEB
                t.go(WEB + "/web", 12)
                res["first"] = t.shot("away-1")
                res["play"] = t.play("Sintel")
            finally:
                req = urllib.request.Request(f"{WEB}/:/prefs?LanNetworksBandwidth=&allowedNetworks=192.168.0.0%2F16%2C172.16.0.0%2F12", method="PUT", headers={"X-Plex-Token": TOK})
                urllib.request.urlopen(req, timeout=20)
    save(kind, res)


run(sys.argv[1])
