#!/usr/bin/env python3
"""The films, one function each (runs on os-lab).  [PC_RES=1280x720] shoot.py a_win ..."""
import json, shutil, subprocess, sys, time
from pathlib import Path
import pc, see
from film import OUT, Film
from pc import H, W, Qmp

IMG = "/lab/iso/"
PASSWORD = "try-mint-27"   # the two virtual PCs' only account, "me"; they live on the lab's own bridge
MINT_END = "Installation finished"
DX, DY = (W - 1920) // 2, (H - 1080) // 2   # Windows Setup's window is centred, so its buttons move with the screen's size


def box(x, y, w, h):
    return [x + DX, y + DY, w, h]


NEXT = box(1174, 763, 94, 25)


def fresh(name):
    if pc.running(name):
        Qmp(name)("quit"); pc.off(name)
    shutil.rmtree(pc.VM / name, ignore_errors=True)


def still(q, name):
    q.shot(OUT / f"{name}.png")


def setup_to_edition(f, q):
    see.wait(q, "Language to install", 90); time.sleep(1.2)
    f.mark("setup-opens", box(604, 262, 712, 556))
    f.click("next-language", NEXT, 0.3)
    see.wait(q, "Keyboard or input method"); f.click("next-keyboard", NEXT, 0.3)
    see.wait(q, "Repair my PC"); f.click("agree", box(650, 500, 14, 14), 0.6); f.click("next-option", NEXT, 0.3)
    see.wait(q, "Enter Product key|Dashes will be added"); time.sleep(0.6); f.click("no-key", box(650, 706, 138, 16), 0.3)
    see.wait(q, "Please select the image"); time.sleep(0.6); f.click("pro", box(656, 546, 100, 14), 0.8); f.click("next-edition", NEXT, 0.3)


def a_win():
    """The older PC: 4 GB, no TPM. Windows 11's own setup from the stick until it stops."""
    fresh("win")
    q = pc.start("win", 4, tpm=False, usb=IMG + "win-usb.img")
    f = Film(q, "a-win-refused")
    f.mark("power-on", [0, 0, W, H])
    setup_to_edition(f, q)
    b = see.wait(q, "must support TPM")
    f.mark("refused", box(640, 325, 640, 180)); f.mark("reason", b)
    f.glide(1100 + DX, 640 + DY)
    time.sleep(5)
    still(q, "a-win-refused")
    f.done()


def tap(f, q, id_, words, secs=60, pause=1.0, wait=0.6):
    """Waits for words on the screen, then clicks them."""
    see.wait(q, words, secs); time.sleep(pause)
    f.click(id_, see.wait(q, words, 10), wait)


def win_copy(q, f, until=("country or region", "United States")):
    """From the disk page to the first question after the restarts. Writes the minutes and the restarts."""
    if not see.find(q, "Keep nothing"):
        see.wait(q, "Unallocated Space"); time.sleep(1); f.click("next-disk", NEXT, 0.5)
    see.wait(q, "ve chosen to|Keep nothing")   # Setup's pale headings do not read, its body text does
    time.sleep(1); f.click("install", NEXT, 0.5)
    t = time.time(); f.mark("copying", [0, 0, W, H]); pulled = False
    while not any(see.find(q, w) for w in until):
        if not pulled and any(e == "RESET" and w > t for w, e in q.events):
            q.pull_stick(); pulled = True; f.mark("stick-out", [0, 0, W, H])
        if time.time() - t > 3600:
            raise SystemExit(f"none of {until} after 60 min")
        time.sleep(1)
    f.mark("first-question", [0, 0, W, H])
    if until[0] != "country or region":
        return
    (Path("/lab/raw") / "b-win-setup.json").write_text(json.dumps({"install_click_to_first_question_s": round(time.time() - t, 1), "restarts": sum(e == "RESET" and w > t for w, e in q.events), "date": time.strftime("%F")}, indent=1))


def b_win_practice():
    """Picks a hand-driven setup up at the disk page."""
    q = Qmp("win"); f = Film(q, "b-win-practice")
    try:
        win_copy(q, f)
    finally:
        still(q, "b-win-practice-last"); f.done()


def b_win_rest():
    """The rest of setup from the PC's name on, for the run of 2026-12-25 that the lab's own KVM fault stopped in a restart
    (raw/b-win-crash.txt)."""
    q = pc.start("win", 8)
    f = Film(q, "b-win-rest")
    f.mark("power-on", [0, 0, W, H])
    try:
        win_questions(q, f, first=False)
    finally:
        still(q, "b-win-rest-last"); f.done()


def b_win_local():
    """The Windows PC that gets measured: the same setup from a stick with autounattend.xml, which makes the local account "me"
    the way Microsoft documents for PC makers. Not a timing."""
    fresh("win")
    q = pc.start("win", 8, usb=IMG + "win-usb-local.img")
    f = Film(q, "b-win-local")
    try:
        setup_to_edition(f, q)
        see.wait(q, "MICROSOFT SOFTWARE LICENSE"); time.sleep(1); f.click("accept", NEXT, 0.5)
        win_copy(q, f, until=("Recycle Bin",))
        time.sleep(30)
    finally:
        still(q, "b-win-local-last"); f.done()


W_YES = [989, 582, 128, 44]   # the blue button of every first-start question, at 1280x720


def win_questions(q, f, first=True):
    """Windows' first-start questions, up to the empty Microsoft account form. Nothing is typed into the form. The
    update it starts by itself is put off with its own "Update later", as updates are measured apart (test F)."""
    t0, pages = time.time(), []

    def page(id_, words, *do, secs=420):
        see.wait(q, words, secs); time.sleep(3)
        still(q, f"b-win-{id_}"); f.mark(id_, [0, 0, W, H]); pages.append(id_)
        for a in do:
            if isinstance(a, str): q.text(a); time.sleep(1.2)
            else: f.click(id_ + "-answer", a, 1.0)
        for _ in range(4):     # a fresh page can swallow the first click
            time.sleep(6)
            if not see.find(q, words.split("|")[0]): return
            if do: f.click(id_ + "-again", do[-1], 1.0)

    if first:
        page("country", "country or region", W_YES)
        page("keyboard", "right keyboard layout", W_YES)
        page("second-keyboard", "second keyboard layout", W_YES)
    page("pc-name", "Name your device", [700, 376, 240, 28], "win-pc", W_YES, secs=900)
    page("use", "Set up for personal use", [690, 232, 400, 100], W_YES)
    see.wait(q, "Update later", 420); time.sleep(3); f.mark("update-starts", [0, 0, W, H]); pages.append("update-starts")
    for i in range(7):
        still(q, f"b-win-slide-{i + 1}"); f.click(f"slide-{i + 1}", [986, 273, 40, 40], 2.2)
    f.click("update-later", see.wait(q, "Update later", 20), 3)
    see.wait(q, "Get the latest updates", 20); still(q, "b-win-update-later"); pages.append("update-later")
    f.click("update-later-again", [590, 453, 98, 22], 3)
    see.wait(q, "Unlock your Microsoft", 600); time.sleep(4); still(q, "b-win-account"); f.mark("account", [0, 0, W, H]); pages.append("account")
    f.click("sign-in", [986, 580, 128, 42], 2)
    see.wait(q, "add your Microsoft account", 60); time.sleep(5); still(q, "b-win-account-form"); f.mark("account-form", [0, 0, W, H]); pages.append("account-form")
    p = Path("/lab/raw/b-win-setup.json"); d = json.loads(p.read_text())
    d.update(first_question_to_account_form_s=round(time.time() - t0, 1), pages_after_install=pages, restarts_in_all=sum(e == "RESET" for _, e in q.events),
             clicks=[e["id"] for e in f.events if e["do"] == "click"])
    p.write_text(json.dumps(d, indent=1))


def b_win_setup():
    """The newer PC (8 GB, TPM): Windows 11 setup from the plain stick to the Microsoft account screen. Nobody signs in and
    no account is made. The stick comes out at the first restart, as a person would do it."""
    fresh("win")
    q = pc.start("win", 8, usb=IMG + "win-usb.img")
    f = Film(q, "b-win-setup")
    f.mark("power-on", [0, 0, W, H])
    try:
        setup_to_edition(f, q)
        see.wait(q, "MICROSOFT SOFTWARE LICENSE"); time.sleep(1); f.click("accept", NEXT, 0.5)   # the button is where Next was
        win_copy(q, f)
        win_questions(q, f)
    finally:
        still(q, "b-win-setup-last"); f.done()


# ---- Linux Mint ------------------------------------------------------------------------------------------------------------
MINT = IMG + "linuxmint-27-cinnamon-64bit.iso"
M_NEXT = box(1248, 825, 85, 34)


def mint_live(q, f):
    """From power-on to the desktop that runs from the stick. The pointer is nudged so the desktop shows it."""
    see.wait(q, "Install Linux Mint", 240)
    f.mark("live-desktop", [0, 0, W, H])
    time.sleep(1.5)


def a_mint_live():
    """The same older PC (4 GB, no TPM), Mint's stick instead: the desktop runs from the stick, nothing is installed yet."""
    fresh("mint")
    q = pc.start("mint", 4, tpm=False, usb=MINT)
    f = Film(q, "a-mint-live")
    f.mark("power-on", [0, 0, W, H])
    mint_live(q, f)
    still(q, "a-mint-live")
    f.click("files", [66, H - 38, 28, 32], 3.5)
    f.click("menu", [2, H - 38, 40, 36], 3.0)
    still(q, "a-mint-live-menu")
    q.keys("esc"); time.sleep(1.5)
    f.done()
    q.keys("alt", "f4"); time.sleep(2)
    mint_install(q, Film(q, "a-mint-install"), "a-mint-install")


def b_mint():
    """The newer PC (8 GB, TPM), alone on the lab: Mint from the stick to its own desktop, timed."""
    fresh("mint")
    q = pc.start("mint", 8, usb=MINT)
    f = Film(q, "b-mint-setup")
    f.mark("power-on", [0, 0, W, H])
    mint_live(q, f)
    mint_install(q, f, "b-mint-setup")


def a_mint_install():
    """The second half of a_mint_live alone, on the live desktop it left running."""
    q = Qmp("mint")
    mint_install(q, Film(q, "a-mint-install"), "a-mint-install")


def mint_install(q, f, name):
    """The installer from its icon to its last screen. Returns seconds from the Install click to the end message."""
    x, y, w, h = see.wait(q, "Install Linux Mint", 20)
    f.click("install-icon", [x, y - 58, w, 58 + h], 0.3, n=2)   # the icon stands above its words
    see.wait(q, "Welcome to Linux Mint", 60); time.sleep(1.2); still(q, name + "-welcome")
    f.click("lets-go", box(811, 669, 296, 46), 1.8)
    for step in ("next-language", "next-timezone", "next-keyboard"):
        f.click(step, M_NEXT, 1.8)
    x = 897
    f.click("name", box(x, 309, 278, 34), 0.3); f.type("name-typed", box(x, 309, 278, 34), "me")
    for id_, y, text in (("pc-name", 370, "mint-pc"), ("username", 453, "me"), ("password", 497, PASSWORD), ("password-again", 541, PASSWORD)):
        f.click(id_, box(x, y - 17, 278, 34), 0.25); q.keys("ctrl", "a"); f.type(id_ + "-typed", box(x, y - 17, 278, 34), text, 0.3)
    f.click("no-password-at-login", box(1124, 584, 50, 20), 1.0)
    f.click("next-account", M_NEXT, 1.8)
    still(q, name + "-disk")
    f.click("next-disk", M_NEXT, 1.5); f.click("erase-yes", box(1160, 548, 85, 34), 2.0)
    f.click("next-options", M_NEXT, 2.0)
    f.click("install", M_NEXT, 0.5)
    t = time.time()
    f.mark("copying", [0, 0, W, H]); time.sleep(25); f.done()
    see.wait(q, MINT_END, 1500)
    secs = round(time.time() - t, 1)
    g = Film(q, name + "-end")
    g.mark("installed", box(662, 438, 596, 156)); time.sleep(2.5); still(q, name + "-done")
    g.click("restart-yes", box(1160, 548, 85, 34), 0.5)
    see.wait(q, "remove the installation medium", 90)
    g.mark("remove-stick", box(740, 600, 440, 40)); time.sleep(2); q.pull_stick(); time.sleep(1); g.mark("enter", [0, 0, W, H]); q.keys("ret")
    r = time.time()
    time.sleep(8); see.wait(q, "Welcome|Home|Computer", 240)
    g.mark("own-desktop", [0, 0, W, H]); time.sleep(4); still(q, name + "-desktop"); g.done()
    (Path("/lab/raw") / f"{name}.json").write_text(json.dumps({"install_click_to_finished_s": secs, "enter_to_desktop_s": round(time.time() - r - 4, 1), "restarts": 1, "date": time.strftime("%F")}, indent=1))
    print(name, secs, flush=True)



# ---- Test G: delete a video while it plays (1600x900) ----------------------------------------------------------------------
def stage(pc_name, cmd, secs=90):
    """Off camera: runs a command inside the PC through its stage hand (share/agent.*) and returns what it printed."""
    id_ = f"{pc_name}-{time.time():.2f}"
    (Path("/lab/share") / f"cmd-{pc_name}").write_text(id_ + "\n" + cmd + "\n")
    out, end = Path("/lab/raw") / f"out-{id_}", time.time() + secs
    while not out.exists():
        if time.time() > end:
            raise SystemExit(f"{pc_name}'s stage hand did not answer: {cmd}")
        time.sleep(0.2)
    time.sleep(0.2); t = out.read_text(); out.unlink()
    return t


def hand_mint(q):
    """Starts the stage hand in a terminal that closes again."""
    q.keys("ctrl", "alt", "t"); time.sleep(4)
    q.text("curl -so /tmp/a.sh 10.77.0.1:8000/agent.sh; systemd-run --user -q -E DISPLAY bash /tmp/a.sh; exit\n", 0.12); time.sleep(3)
    print("stage hand:", stage("mint", "hostname; echo $DISPLAY", 20).split())


def win_set(q, *cmds, wait=3):
    """Before a film: types plain commands into an ordinary PowerShell window, then closes it. (Defender blocks a hidden
    helper that downloads and runs a script, rightly, so Windows has no stage hand.)"""
    q.keys("meta_l", "r"); time.sleep(2.5); q.text("powershell\n", 0.09); time.sleep(5)
    for c in cmds:
        q.text(c + "\n", 0.05); time.sleep(wait)
    q.text("exit\n", 0.09); time.sleep(2)


def g_mint():
    """Files on the left, VLC playing holiday.mp4 on the right. The file goes to the bin, the bin is emptied, the clock runs on.
    Then the terminal: who still holds the deleted file, and the disk's free space before and after VLC closes."""
    q = Qmp("mint")
    stage("mint", "pkill vlc; pkill nemo; pkill -if mintinstall; pkill -if mintupdate; test -f ~/Videos/holiday.mp4 || curl -so ~/Videos/holiday.mp4 http://10.77.0.1:8000/holiday.mp4")
    stage("mint", "setsid -f nemo ~/Videos >/dev/null 2>&1; sleep 4"); q.keys("meta_l", "left"); time.sleep(1.5)
    stage("mint", "setsid -f vlc --no-qt-privacy-ask ~/Videos/holiday.mp4 >/dev/null 2>&1; sleep 4"); q.keys("meta_l", "right"); time.sleep(3)
    q.move(520, 560); time.sleep(1)
    f = Film(q, "g-mint-delete")
    try:
        f.mark("playing", [800, 16, 800, 850]); time.sleep(3)
        f.click("file", [205, 136, 80, 66], 1.2)
        f.mark("delete-key", [205, 136, 80, 66]); q.keys("delete"); time.sleep(3.5); still(q, "g-mint-deleted")
        f.click("bin", [28, 380, 70, 14], 2.5); still(q, "g-mint-bin")
        f.click("empty", [625, 110, 168, 33], 2.0); still(q, "g-mint-empty-asks")
        f.click("empty-yes", [492, 476, 107, 32], 0.5)
        f.mark("gone", [0, 16, 800, 850]); time.sleep(8); still(q, "g-mint-still-playing")
    finally:
        f.done()
    # the proof, filmed: the same video still playing, the terminal in the left half
    q.keys("ctrl", "alt", "t"); time.sleep(3); q.keys("meta_l", "left"); time.sleep(1.5)
    for _ in range(3): q.keys("ctrl", "shift", "equal"); time.sleep(0.3)
    q.text("PS1='$ '; clear\n"); time.sleep(1)
    f = Film(q, "g-mint-space")
    left = [0, 16, 800, 850]
    try:
        f.type("lsof", left, "lsof -a -c vlc +L1 | awk '$7 > 1e8 {print $1, $7, $NF}'\n", 4)
        f.type("free-before", left, "df -m --output=avail /\n", 3); still(q, "g-mint-space-before")
        f.click("close-vlc", [1572, 5, 22, 22], 3)
        f.type("free-after", left, "df -m --output=avail /\n", 3)
        f.type("lsof-after", left, "lsof -a -c vlc +L1 | wc -l\n", 4); still(q, "g-mint-space-after")
    finally:
        f.done()



# ---- Test H: install VLC the beginner's way --------------------------------------------------------------------------------
def fresh_mint():
    """Mint as it was right after installing (the "fresh" snapshot), at its desktop, first-start windows closed."""
    if pc.running("mint"):
        Qmp("mint")("quit"); pc.off("mint")
    time.sleep(1); pc.sh("python3", "pc.py", "revert", "mint", "fresh")
    q = pc.start("mint", 8)
    see.wait(q, "Welcome to Linux Mint", 180); time.sleep(4)
    q.click(1558, 34); time.sleep(1); q.click(1184, 161); time.sleep(2)
    return q


def wait_colour(q, x, y, ok, secs):
    """Waits until the pixel at x,y passes ok(r, g, b)."""
    end = time.time() + secs
    while True:
        q.shot(f"/tmp/col-{q.name}.png")
        c = subprocess.run(["convert", f"/tmp/col-{q.name}.png", "-crop", f"1x1+{x}+{y}", "-depth", "8", "rgb:-"], capture_output=True).stdout
        if ok(*c[:3]): return
        if time.time() > end: raise SystemExit(f"{q.name}: colour at {x},{y} stayed {tuple(c[:3])}")
        time.sleep(0.4)


def h_mint():
    """From the menu to VLC open, through Software Manager. Clicks and seconds are counted from the track."""
    q = fresh_mint(); q.move(800, 500); time.sleep(20)
    f = Film(q, "h-mint-vlc")
    try:
        f.click("menu", [2, 862, 40, 36], 1.5)
        f.click("software-manager", [14, 664, 150, 24], 2)
        for _ in range(60):
            time.sleep(1)
            if see.find(q, "Featured") or see.find(q, "Categories"): break
        f.mark("store-ready", [400, 60, 800, 730])
        f.click("search", [450, 66, 160, 28], 0.4); f.type("search-typed", [450, 66, 160, 28], "vlc", 3.5)
        f.click("vlc", [413, 118, 252, 90], 4); still(q, "h-mint-page")
        f.click("install", [1013, 114, 180, 32], 1)
        see.wait(q, "Additional software", 60); time.sleep(1); still(q, "h-mint-extra")
        f.click("continue", [946, 605, 90, 34], 1)
        see.wait(q, "Authentication is required", 60); time.sleep(1); still(q, "h-mint-password")
        f.type("password", [656, 490, 288, 36], PASSWORD, 0.4); f.mark("authenticate", [806, 562, 180, 40]); q.keys("ret")
        wait_colour(q, 1160, 120, lambda r, g, b: r > 200 and g < 110, 300)     # the red Remove button (OCR can't read it)
        f.mark("installed", [1066, 114, 180, 34]); time.sleep(1.2)
        f.click("launch", [1066, 114, 70, 34], 6); still(q, "h-mint-open"); f.mark("open", [0, 0, W, H]); time.sleep(2)
    finally:
        still(q, "h-mint-last"); f.done()



# ---- Test K: a slow tour of the fresh desktop ------------------------------------------------------------------------------
def k_mint():
    """Menu, files, settings, then the theme and the panel changed by hand."""
    q = fresh_mint(); q.move(800, 500); time.sleep(15)
    f = Film(q, "k-mint-tour")
    try:
        f.mark("desktop", [0, 0, W, H]); time.sleep(3)
        f.click("menu", [2, 862, 40, 36], 2.5); still(q, "k-mint-menu")
        for id_, y in (("office", 584), ("sound-video", 614), ("internet", 554)):
            f.glide(256, y, 0.7); f.mark(id_, [196, y - 14, 125, 28]); time.sleep(1.6)
        q.keys("esc"); time.sleep(1)
        f.click("files", [66, 862, 28, 36], 4); still(q, "k-mint-files")
        f.click("close-files", [1172, 144, 22, 22], 1.5)
        f.click("menu-again", [2, 862, 40, 36], 1.8)
        f.click("settings", [14, 696, 150, 24], 4.5); still(q, "k-mint-settings")
        f.click("themes", [806, 256, 56, 66], 5)
        f.click("dark", [756, 308, 188, 108], 3); still(q, "k-mint-dark")
        f.click("purple", [1092, 465, 38, 34], 3); still(q, "k-mint-purple")
        f.click("panel", [600, 866, 400, 30], 2, b="right")
        f.click("move-panel", [690, 706, 90, 22], 2); still(q, "k-mint-move")
        f.click("top", [700, 4, 200, 26], 3); still(q, "k-mint-top"); f.mark("panel-on-top", [0, 0, W, 40]); time.sleep(2)
    finally:
        still(q, "k-mint-last"); f.done()



# ---- G, H and K on Windows -------------------------------------------------------------------------------------------------
def fresh_win():
    """Windows as it was right after installing (the "fresh" snapshot), at its desktop."""
    if pc.running("win"):
        Qmp("win")("quit"); pc.off("win")
    time.sleep(1); pc.sh("python3", "pc.py", "revert", "win", "fresh")
    q = pc.start("win", 8)
    time.sleep(20)                                             # the first frames after power-on are plain white
    wait_colour(q, 1500, 700, lambda r, g, b: b > r + 60, 240)          # the wallpaper's blue sea, not the sign-in picture...
    wait_colour(q, 300, 890, lambda r, g, b: min(r, g, b) > 225, 240)   # ...and the taskbar
    q.move(1200, 500); time.sleep(60)
    return q


def k_win():
    """Start, files, settings. The Widgets board stays closed: it shows the town the internet address points to."""
    q = fresh_win()
    # Files and Settings are opened once off camera: a tour, not a timing, and their first start is slow on the lab's disk.
    q.click(948, 878); see.wait(q, "Gallery", 90); time.sleep(3); q.keys("alt", "f4"); time.sleep(2)
    q.keys("meta_l", "i"); see.wait(q, "Local Account", 90); time.sleep(5); q.keys("alt", "f4"); time.sleep(3); q.move(1200, 500)
    f = Film(q, "k-win-tour")
    try:
        f.mark("desktop", [0, 0, W, H]); time.sleep(3)
        f.click("start", [484, 860, 36, 36], 4); still(q, "k-win-start")
        f.mark("pinned", [460, 180, 720, 250]); time.sleep(2)
        q.move(800, 600); time.sleep(0.5)
        for _ in range(8):
            q.button(True, "wheel-down"); q.button(False, "wheel-down"); time.sleep(0.12)
        time.sleep(3); still(q, "k-win-start-all")
        q.keys("esc"); time.sleep(1.5)
        f.click("files", [930, 860, 36, 36], 1); see.wait(q, "Gallery", 60); time.sleep(3); still(q, "k-win-files")
        q.keys("alt", "f4"); f.mark("close-files", [0, 0, W, H]); time.sleep(2)
        f.click("start-again", [484, 860, 36, 36], 2.5)
        f.click("settings", [830, 234, 60, 70], 1); see.wait(q, "Local Account", 60); time.sleep(3); still(q, "k-win-settings")
        f.mark("sign-in-card", [566, 336, 566, 176]); time.sleep(3)
        f.click("personalization", [186, 386, 340, 36], 4); still(q, "k-win-personalization")
    finally:
        still(q, "k-win-last"); f.done()


def h_win():
    """From the taskbar's Store to VLC open. Clicks and seconds are counted from the track."""
    q = fresh_win()
    f = Film(q, "h-win-vlc")
    try:
        f.click("store", [1040, 860, 36, 36], 2)
        see.wait(q, "Home", 120); f.mark("store-ready", [66, 8, 1000, 784]); time.sleep(4); still(q, "h-win-store")
        f.click("search", [160, 20, 560, 34], 0.6); f.type("search-typed", [160, 20, 560, 34], "vlc", 2.5); still(q, "h-win-suggest")
        q.keys("ret"); see.wait(q, "All departments", 60); time.sleep(3); still(q, "h-win-results")
        f.mark("first-result", [196, 268, 820, 370]); time.sleep(3)
        hit = [b for t, b in see.lines(q) if see.norm(t) == "vlc" and b[1] > 200]
        if not hit: raise SystemExit("no VLC card on the results page")
        x, y, w, h = hit[-1]
        f.click("vlc", [x - 80, y - 10, 200, 60], 2); see.wait(q, "VideoLAN", 60); time.sleep(2); still(q, "h-win-page")
        f.click("install", [212, 314, 248, 64], 4); still(q, "h-win-getting-ready")
        see.wait(q, "changes to your device", 600); f.mark("uac", [516, 206, 566, 490]); time.sleep(2); still(q, "h-win-uac")
        f.click("yes", [546, 628, 250, 38], 3)
        wait_colour(q, 44, 307, lambda r, g, b: r > 190 and 70 < g < 190 and b < 110, 240)     # its orange desktop icon
        f.mark("installed", [212, 314, 248, 64]); time.sleep(3); still(q, "h-win-installed")
        f.mark("open-icon", [6, 270, 80, 110]); q.click(44, 312); time.sleep(0.12); q.click(44, 312)
        time.sleep(8); still(q, "h-win-open"); f.mark("open", [0, 0, W, H]); time.sleep(2)
    finally:
        still(q, "h-win-last"); f.done()


def g_win():
    """On the PC h_win left: the same delete as on Mint, in VLC and then in Windows' own Media Player."""
    q = Qmp("win")
    clean = "Stop-Process -Name vlc,WinStore.App,Microsoft.Media.Player -ea 0; (New-Object -ComObject Shell.Application).Windows() | % { $_.Quit() }"
    get = "curl.exe -so Videos\\holiday.mp4 http://10.77.0.1:8000/holiday.mp4"
    vlc = '& "C:\\Program Files\\VideoLAN\\VLC\\vlc.exe" --no-qt-privacy-ask --no-qt-updates-notif $HOME\\Videos\\holiday.mp4; exit'
    for name in sys.argv[2:] or ("vlc", "own"):
        win_set(q, clean, get, "explorer.exe $HOME\\Videos; exit", wait=8)
        see.wait(q, "Gallery", 60); time.sleep(2)
        q.click(1000, 86); time.sleep(0.6); q.keys("meta_l", "left"); time.sleep(2); q.keys("esc"); time.sleep(1)      # a click first: a new window can open unfocused
        if name == "vlc":
            q.keys("meta_l", "r"); time.sleep(2.5); q.text("powershell\n", 0.09); time.sleep(5); q.text(vlc + "\n", 0.05); time.sleep(6)
            q.click(1000, 138); time.sleep(0.6)
        else:
            x, y, w, h = see.wait(q, "holiday", 20)
            q.click(x + w / 2, y - 40); time.sleep(0.6); q.keys("ret"); time.sleep(10)
            if see.find(q, "Select an app"): q.keys("ret"); time.sleep(10)
        q.keys("meta_l", "right"); time.sleep(2); q.keys("esc"); time.sleep(1.5)
        still(q, f"g-win-{name}-set")
        hit = [b for t, b in see.lines(q) if see.norm(t) == "holiday" and b[0] < 700 and b[1] > 180]
        if not hit: raise SystemExit("the file is not on screen, on the left")
        x, y, w, h = hit[0]; it = [x + w // 2 - 65, y - 124, 130, 146]
        f = Film(q, f"g-win-{name}")
        try:
            f.mark("playing", [806, 0, 794, H]); time.sleep(3)
            f.click("file", it, 1)
            f.mark("delete-key", it); q.keys("delete"); time.sleep(5); still(q, f"g-win-{name}-deleted")
            if name == "vlc":
                q.keys("ctrl", "l"); time.sleep(0.6); q.text("Recycle Bin\n", 0.09); time.sleep(3); f.mark("bin", [206, 170, 594, 80])
                f.click("bin-menu", [280, 590, 40, 20], 2, b="right")
                f.click("empty", [310, 426, 330, 36], 3); still(q, "g-win-vlc-ask")
                f.mark("empty-yes", [500, 300, 600, 240]); q.keys("alt", "y"); time.sleep(4)
                f.mark("gone", [206, 170, 594, 80]); time.sleep(5)
            else: time.sleep(4)
        finally:
            still(q, f"g-win-{name}-last"); f.done()



# ---- Test F: all updates, from the fresh install ---------------------------------------------------------------------------
def net_bytes(name):
    """(received, sent) by the PC so far, counted on its cable outside it."""
    d = Path(f"/sys/class/net/tap-{name}/statistics")
    return int((d / "tx_bytes").read_text()), int((d / "rx_bytes").read_text())


def f_mint():
    """From the shield in the panel until Update Manager says up to date; then a restart if it asks for one."""
    q = fresh_mint(); q.move(800, 500); time.sleep(20)
    n0, seen, n = net_bytes("mint"), [], 0
    f = Film(q, "f-mint-updates")
    try:
        f.click("shield", [1464, 868, 22, 24], 4); still(q, "f-mint-welcome")
        f.click("ok", [806, 672, 48, 32], 5); still(q, "f-mint-first")
        f.click("refresh", [570, 212, 62, 40], 3)
        end, last, installing = time.time() + 2400, "", False
        while time.time() < end:
            t = " / ".join(t for t, b in see.lines(q) if 160 < b[1] < 760 and 400 < b[0] < 1210)
            if t != last: print(round(time.time() - f.t0 if hasattr(f, "t0") else 0), t[:150], flush=True); seen.append(t[:600]); last = t
            if "Authentication" in t:
                n += 1; f.type(f"password-{n}", [656, 490, 288, 36], PASSWORD, 0.4); q.keys("ret"); f.mark(f"authenticate-{n}", [806, 562, 180, 40]); time.sleep(3)
            elif "Apply the Update" in t:
                still(q, "f-mint-self"); b = see.find(q, "Apply the Update")
                if b: f.click("apply", [b[0] - 14, b[1] - 10, b[2] + 28, b[3] + 20], 4)
            elif "Additional software" in t:
                time.sleep(1); still(q, "f-mint-extra"); f.click("continue", [888, 637, 88, 34], 2); installing = True
            elif "updates selected" in " ".join(x for x, _ in see.lines(q)) and "Installing packages" not in t and not installing:
                time.sleep(2); still(q, "f-mint-list"); f.click("install-updates", [656, 212, 94, 40], 4)
            elif installing and ("up to date" in t or "reboot" in t.lower()):
                break
            time.sleep(1.5)
        else: raise SystemExit("updates not finished after 40 minutes")
        f.mark("up-to-date", [406, 146, 788, 600]); time.sleep(4); still(q, "f-mint-done")
    finally:
        still(q, "f-mint-last"); f.done()
        n1 = net_bytes("mint")
        (Path("/lab/raw") / "f-mint.json").write_text(json.dumps({"received_bytes": n1[0] - n0[0], "sent_bytes": n1[1] - n0[1], "screens": seen}, indent=1))



def live(q, f, name, secs, until=None):
    """Films while steps arrive in /lab/live-NAME, one JSON list a line: ["click", id, box, wait], ["still", name],
    ["keys", ...], ["mark", id, box], ["end"]. The log keeps every change of what the screen says. For screens nobody has seen before."""
    steps, done, last, end = Path(f"/lab/live-{name}"), 0, "", time.time() + secs
    steps.write_text(""); net0 = net_bytes(q.name)
    while time.time() < end:
        for line in steps.read_text().splitlines()[done:]:
            s = json.loads(line); done += 1; print(f"{time.time() - f.t0:.1f} STEP {line}", flush=True)
            if s[0] == "end": return
            if s[0] == "click": f.click(s[1], s[2], s[3] if len(s) > 3 else 2)
            elif s[0] == "still": still(q, s[1])
            elif s[0] == "keys": q.keys(*s[1:])
            elif s[0] == "text": q.text(s[1], 0.09)
            elif s[0] == "mark": f.mark(s[1], s[2])
            elif s[0] == "right": f.click(s[1], s[2], s[3] if len(s) > 3 else 2, b="right")
            elif s[0] == "double": f.click(s[1], s[2], s[3] if len(s) > 3 else 2, n=2)
            elif s[0] == "glide": f.glide(s[1], s[2])
            elif s[0] == "stick": stick(q, s[1]); f.mark("stick-in", [0, 0, W, H])
        t = " / ".join(t for t, b in see.lines(q) if len(t) > 4 and b[1] < 830)
        if t != last:
            r = net_bytes(q.name); print(f"{time.time() - f.t0:.1f} [{(r[0] - net0[0]) / 1e6:.0f} MB in] {t[:700]}", flush=True); last = t
        if until and see.norm(until) in see.norm(t): return
        time.sleep(1)
    print("time limit reached", flush=True)


def f_win():
    """Settings > Windows Update from the fresh install, steered live; the restarts are in the film."""
    q = fresh_win(); n0 = net_bytes("win")
    f = Film(q, "f-win-updates")
    try:
        f.click("start", [484, 860, 36, 36], 2.5); f.click("settings", [830, 234, 60, 70], 1)
        see.wait(q, "Local Account", 90); time.sleep(3)
        f.click("windows-update", [186, 736, 340, 36], 5); still(q, "f-win-first")
        live(q, f, "f_win", 7200)
    finally:
        still(q, "f-win-last"); f.done()
        n1 = net_bytes("win")
        (Path("/lab/raw") / "f-win.json").write_text(json.dumps({"received_bytes": n1[0] - n0[0], "sent_bytes": n1[1] - n0[1], "resets": [round(t - f.t0, 1) for t, e in q.events if e == "RESET"]}, indent=1))


def stick(q, fs):
    """Plugs a USB stick into the running PC: /lab/usb/exfat.img or ntfs.img (a copy, so every run starts clean)."""
    shutil.copy(f"/lab/usb/{fs}.img", f"/lab/usb/in-{q.name}.img")
    q("blockdev-add", **{"node-name": "in0", "driver": "raw", "file": {"driver": "file", "filename": f"/lab/usb/in-{q.name}.img"}})
    q("device_add", driver="usb-storage", id="in", drive="in0", removable=True)


def act():
    """shoot.py act win|mint FILM [SNAPSHOT]: films a PC steered live through /lab/live-FILM. With SNAPSHOT it boots that first;
    without, the PC stays as it is."""
    name, film = sys.argv[2:4]
    if len(sys.argv) > 4:
        if pc.running(name): Qmp(name)("quit"); pc.off(name)
        time.sleep(1); pc.sh("python3", "pc.py", "revert", name, sys.argv[4])
        q = pc.start(name, 8); time.sleep(20)
        if name == "win":
            wait_colour(q, 800, 450, lambda r, g, b: min(r, g, b) < 235, 240); wait_colour(q, 300, 890, lambda r, g, b: min(r, g, b) > 225, 240)
        else: wait_colour(q, 72, 880, lambda r, g, b: r > 200 and b < 150, 240)
        time.sleep(60)
    q = Qmp(name); print("ready", flush=True); f = Film(q, film)
    try: live(q, f, film, 1800)
    finally: still(q, f"{film}-last"); f.done()


if __name__ == "__main__":
    for n in sys.argv[1:2]:
        globals()[n]()
