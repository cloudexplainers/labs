"""What is filmed, app by app. Off-camera sign-ins end in a saved login that the takes reuse."""
import os, time
from pathlib import Path
from film import NAME, STATES, film
PW = "lab-only-pass-1"; SEED = Path(os.environ.get("SEED", "/work/seed")); U = f"http://{NAME}"


def A(action, **k):
    return {"action": action, **k}


def click(sel, id=None, **k):
    return A("click", selector=sel, **({"id": id} if id else {}), **k)


def typ(sel, text, id=None, **k):
    return A("type", selector=sel, text=text, **({"id": id} if id else {}), **k)


def look(sel, id, **k):
    return A("mark", selector=sel, id=id, **k)


def until(sel, id=None, **k):
    return A("wait", **{"for": sel}, **({"id": id} if id else {}), **k)


def quiet(name, url, actions, **k):
    film(name, url, actions, keep=False, **k)


# ---------------------------------------------------------------- off camera: signing in once, so no take starts at a login page
ENVF = dict(l.split("=", 1) for l in Path(os.environ.get("LAB_ENV", ".env")).read_text().splitlines() if "=" in l and not l.startswith("#"))
MASTER = "correct-horse-battery-9"
DOCKER = os.environ.get("LAB_DOCKER", "docker compose")          # how to reach the server's docker, e.g. "ssh lab docker compose"


def login(state, url, user, pw, go="button[type=submit]", u="you", p=PW, done=5):
    quiet("in_" + state, url, [typ(user, u), typ(pw, p), click(go), A("wait", seconds=done)], save_state=state)


def in_nextcloud():
    login("nextcloud", U + ":8080/login", "#user", "#password", p=ENVF["NEXTCLOUD_PASSWORD"])
    # the welcome window of a new account opens over the files once: close it here
    quiet("in_nextcloud", U + ":8080/apps/files/files", [A("wait", seconds=4), click("[role=dialog] button[aria-label='Close']"), A("wait", seconds=2)], state="nextcloud", save_state="nextcloud")


def in_paperless():
    login("paperless", U + ":8000/accounts/login/", "input[name=login]", "input[name=password]", p=ENVF["PAPERLESS_PASSWORD"])


def in_mealie():
    login("mealie", U + ":9000/login", "input >> nth=0", "input[type=password]", u="you@example.com")


def in_pihole():
    quiet("in_pihole", U + ":8053/admin/login", [typ("input[type=password]", ENVF["PIHOLE_PASSWORD"]), A("press", key="Enter"), A("wait", seconds=4)], save_state="pihole")


def in_ha():
    login("ha", U + ":8123", "input[name=username]", "input[name=password]", go="text=Log in >> nth=-1")


def in_immich():
    login("immich", U + ":2283/auth/login", "input[type=email]", "input[type=password]", u="you@example.com")


def in_jellyfin():
    login("jellyfin", U + ":8096/web/", "#txtManualName", "#txtManualPassword", go=".manualLoginForm button[type=submit]")


# ---------------------------------------------------------------- off camera: first run of the apps that have no simple API
WATCH = [("Photos", "http://immich:2283"), ("Films", "http://jellyfin:8096"), ("Files", "http://nextcloud:80/login"), ("Passwords", "http://vaultwarden:80"), ("Paper", "http://paperless:8000"), ("PDF tools", "http://stirling:8080"), ("Recipes", "http://mealie:9000"), ("Ad blocker", "http://pihole:80/admin")]


def kuma_db():
    """The first question of a new Uptime Kuma: which database. It asks once, so it is its own step."""
    quiet("s", U + ":3001", [click("text=SQLite"), click("button:has-text('Next')"), until("#floatingInput", timeout=60)])


def kuma_setup():
    quiet("s", U + ":3001", [typ("#floatingInput", "you"), typ("#floatingPassword", PW), typ("#repeat", PW), click("button[type=submit]"), A("wait", seconds=4)], save_state="kuma")


def kuma_watch():
    for n, url in WATCH:
        quiet("watch", U + ":3001/add", [A("press", key="Escape"), click("#name"), A("press", key="ControlOrMeta+a"), typ("#name", n, delay=0.01), click("#url"), A("press", key="ControlOrMeta+a"), A("type", text=url, delay=0.01), click("#interval"), A("press", key="ControlOrMeta+a"), A("type", text="20"), click("#monitor-submit-btn"), A("wait", seconds=2)], state="kuma")


def vault_setup():
    quiet("s", V + "/#/signup", [typ("input[type=email]", "you@example.com"), click("button:has-text('Continue')"), typ("#input-password-form_new-password", MASTER), typ("#input-password-form_new-password-confirm", MASTER), click("#input-password-form_check-for-breaches"), click("button:has-text('Create account')"), A("wait", seconds=5)], save_state="vault")


V = f"https://{NAME}:8443"


# ---------------------------------------------------------------- the takes
def front():
    film("front", U + ":3000", [A("wait", seconds=1.5), A("scroll", dy=420), look("text=Photos", "photos")], note="One front page for all twelve apps")


def immich():
    film("immich", U + ":2283/photos", [A("wait", seconds=1), typ("input[placeholder*='Search']", os.environ.get("PHOTO_QUERY", "a dog on a beach"), "ask"), A("press", key="Enter", id="enter", after=0.2), until("[data-asset-id], a[href*='/photos/'], img[draggable=false]", "found"), A("wait", seconds=3)], state="immich", note="Search by describing the photo. No tags were added")


def jellyfin():
    film("jellyfin", U + ":8096/web/#/home", [click(".card:has-text('Films') a, .card:has-text('Films')", "films"), click(".card:has-text('Sprite Fright') .cardImageContainer", "play", timeout=30), A("wait", seconds=22)], state="jellyfin", wait=2, note="Films you own, streamed from the laptop. Sprite Fright, CC BY Blender Foundation")


def nextcloud():
    film("nextcloud", U + ":8080/apps/files/files", [click("button:has-text('House')", "folder"), A("wait", seconds=1), click("button[aria-label*='Sharing options'] >> nth=1", "share"), A("wait", seconds=1), click("button[aria-label*='Create a new share link'], button:has-text('Create public link')", "link"), A("wait", seconds=2)], state="nextcloud", wait=1.5, note="Files on your own drive, with a share link")


def vault_http():
    film("vault_http", U + ":8081", [A("wait", seconds=3), look("body", "blocked")], note="The password app over plain http: it refuses, which is right")


CSV = "name,url,username,password\n" + "\n".join(f"{n},https://{n.lower().replace(' ', '-')}.example.com,you,{p}" for n, p in [("Bank", "xK4-lab-1"), ("Email", "xK4-lab-2"), ("Library card", "xK4-lab-3"), ("Power company", "xK4-lab-4"), ("School portal", "xK4-lab-5"), ("Water bill", "xK4-lab-6")])
SIGN_IN = [typ("input[type=email]", "you@example.com"), click("button:has-text('Continue')"), typ("input[type=password]", MASTER, "master"), A("press", key="Enter", id="in")]


def vault_first():
    """Off camera: the welcome pages of a new account, clicked away once."""
    quiet("vault_first", V + "/#/login", SIGN_IN + [A("wait", seconds=3), click("text=Add it later"), click("text=Skip to web app"), A("wait", seconds=2), click("button:has-text('Skip') >> nth=-1"), click("text=Dismiss this checklist"), A("wait", seconds=1)], save_state="vault")


def vault():
    csv = STATES / "chrome-passwords.csv"; csv.write_text(CSV)
    film("vault", V + "/#/login", SIGN_IN + [A("wait", seconds=2), click("button[aria-label='Toggle collapse Tools']", "tools"), click("a:has-text('Import')", "import"), click("ng-select >> nth=-1", "formats"), A("wait", seconds=1), click("text='Chrome'", "chrome"), A("files", selector="input[type=file]", files=[str(csv)], id="file"), click("button:has-text('Import') >> nth=-1", "go"), A("wait", seconds=3), click("button:has-text('Close'), button:has-text('Ok') >> nth=-1", "ok"), click("a:has-text('Vaults')", "back"), A("wait", seconds=2)], state="vault", note="The password app over https, taking in Chrome's saved passwords")


def paperless():
    film("paperless", U + ":8000/documents", [typ("input[name=query]", "washing machine", "ask"), A("wait", seconds=1), A("press", key="Enter", id="enter"), A("wait", seconds=2), A("wait", seconds=1.5)], state="paperless", wait=2, note="A photographed receipt, found by a word printed on it")


def warm(url, ready):
    """Open the page once before the camera runs, so the take doesn't start with its code still arriving over Wi-Fi."""
    def go(page):
        page.goto(url, wait_until="load", timeout=60_000); page.locator(ready).first.wait_for(state="visible", timeout=90_000); page.wait_for_timeout(2000)
    return go


def stirling():
    film("stirling", U + ":8082/merge", [until("button:has-text('Add Files')"), A("files", selector="input[type=file]", files=[str(p) for p in sorted((SEED / "pdf").glob("*.pdf"))], id="add", after=3), click("button:has-text('Merge') >> nth=-1", "merge"), A("wait", seconds=5)], wait=1.5, before=warm(U + ":8082/merge", "button:has-text('Add Files')"), note="Three PDFs into one, without uploading them to a stranger's site")


def blog():
    film("blog", U + ":8089", [A("scroll", dy=4200, step=42, id="story")], note="A made-up recipe page")


def mealie():
    film("mealie", U + ":9000/g/home/r/create/url", [click("text=Parse recipe ingredients after import", "noparse", after=0.2), typ("main input", "http://blog/", "paste"), click("main button:has-text('Create') >> nth=-1", "create"), A("wait", seconds=5), A("scroll", dy=380, id="recipe")], state="mealie", note="Mealie keeps the recipe and drops the story")


def pihole():
    film("pihole", U + ":8053/admin", [A("wait", seconds=2), look(".small-box >> nth=1", "blocked"), click("a[href*='queries'] >> nth=0", "log"), A("wait", seconds=3)], state="pihole", wait=1.5, note="Lookups that were blocked")


def ha():
    film("ha", U + ":8123/light", [click("ha-tile-icon >> nth=0", "bed"), A("wait", seconds=1.2), click("ha-tile-icon >> nth=2", "kitchen"), A("wait", seconds=1.5)], state="ha", wait=2.5, note="Home Assistant's own demo lights")


def kuma():
    film("kuma", U + ":3001/dashboard", [A("wait", seconds=1.5), A("run", cmd=DOCKER + " stop jellyfin", id="stop"), until("text=/\\[Films\\] \\[DOWN\\]/", "red", timeout=70), A("wait", seconds=3)], state="kuma", note="The film server is stopped, and the page notices")
    os.system(DOCKER + " start jellyfin")


def backup():
    film("backup", U + ":9898/#/plan/home-server", [click("button:has-text('Backup Now')", "now"), A("wait", seconds=8)], wait=1.5, note="One press: back up to the second drive")


def drop_vault():
    """The password app stops and its whole folder is deleted."""
    os.system(f"{DOCKER} rm -sf vaultwarden && {DOCKER} exec -T backrest rm -rf /home-data/vaultwarden")


def lose_vault():
    """The bad day. The app starts again with nothing in it."""
    drop_vault(); os.system(f"{DOCKER} up -d --no-deps vaultwarden"); time.sleep(5)


def vault_gone():
    film("vault_gone", V + "/#/login", SIGN_IN + [A("wait", seconds=3)], state="vault", note="After the data was deleted, the right password no longer works")


def restore():
    row = "[class*=tree-view__branch]:has(> * :text-is('vaultwarden')) button >> nth=-1"
    os.system(f"{DOCKER} exec -T backrest rm -rf /home-data/restored")          # Backrest puts the folder inside a new one, so nothing is ever overwritten
    film("restore", U + ":9898/#/plan/home-server", [click("text=/^Backup \\d+.\\d+.\\d+, (?!03:00 AM)/", "pick"), A("scroll", dy=330, over=[980, 600]), click("text=Snapshot Browser", "browse"), A("wait", seconds=1), click("text='home-data'", "open"), A("wait", seconds=1), A("scroll", dy=200, over=[980, 600]), click(row, "more"), click("text=Restore to path", "to"), click("[role=dialog] input", "path"), A("press", key="ControlOrMeta+a", after=0.1), A("type", text="/home-data/restored", id="type"), click("[role=dialog] p >> nth=0", after=0.4), click("[role=dialog] button:has-text('Restore') >> nth=-1", "restore", after=0.8), click("[role=dialog] button:has-text('Confirm')", "confirm"), A("wait", seconds=4)], wait=1.5, note="Put the password app's folder back from the backup")
    drop_vault(); os.system(f"{DOCKER} exec -T backrest mv /home-data/restored/vaultwarden /home-data/vaultwarden && {DOCKER} up -d --no-deps vaultwarden"); time.sleep(5)          # and this moves it into place


def vault_back():
    film("vault_back", V + "/#/login", SIGN_IN + [A("wait", seconds=5)], state="vault", note="The same password works again")
