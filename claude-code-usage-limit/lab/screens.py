#!/usr/bin/env python3
"""Runs the real interactive Claude Code in a pty and records the screen after each step, cell by cell (pyte).

  python3 screens.py steps.json > ../tui.json      (needs `pip install pyte` in a venv)
A step: {"name", "key"|"type", "wait": most seconds, "until": text to wait for}. Rows that hold an email address, a home
path or an organization name are blanked before anything is saved.
"""
import fcntl, json, os, pty, re, select, struct, sys, termios, time
import pyte

COLS, ROWS = int(os.environ.get("COLS", 92)), int(os.environ.get("ROWS", 26))
KEYS = {"enter": b"\r", "esc": b"\x1b", "space": b" ", "down": b"\x1b[B", "up": b"\x1b[A", "tab": b"\t", "left": b"\x1b[D", "right": b"\x1b[C", "ctrl-u": b"\x15"}
PRIVATE = re.compile(r"/Users/(?!Shared)|[\w.+-]+@[\w-]+\.[\w.]+|Organization|Welcome back|Session ID|Claude Max|Claude Pro|~/|cloudexplainers|\bTrim\b|Make /|plugin|/passes", re.I)
MASK = re.compile(r" \([A-Z]\w+/\w+\)|Up to \dx usage until.*")   # only these words are blanked: the time zone, and an offer that ends
conf = json.load(open(sys.argv[1]))
ENV = {"HOME": os.environ["HOME"], "USER": os.environ["USER"], "LANG": "en_US.UTF-8", "TERM": "xterm-256color",
       "PATH": os.path.expanduser("~/.local/bin") + ":/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}
screen, styles, index = pyte.Screen(COLS, ROWS), [], {}
stream = pyte.ByteStream(screen)
pid, fd = pty.fork()
if pid == 0:
    fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", ROWS, COLS, 0, 0))
    os.chdir(conf["cwd"])
    os.execvpe("claude", ["claude", *conf.get("args", [])], ENV)


def text():
    return "\n".join(l.rstrip() for l in screen.display)


def pump(most, least=1.2, settle=1.2, until=None):
    start = last = time.time()
    while time.time() - start < most:
        if select.select([fd], [], [], 0.05)[0]:
            try:
                data = os.read(fd, 65536)
            except OSError:
                return
            stream.feed(data)
            last = time.time()
            if b"\x1b[6n" in data:
                os.write(fd, b"\x1b[1;1R")
        if time.time() - start >= least and time.time() - last >= settle and (not until or until in text()):
            return


def style(c):
    s = (c.fg, c.bg, bool(c.bold), bool(c.reverse))
    if s not in index:
        index[s] = len(styles)
        styles.append(list(s))
    return index[s]


def grab(st):
    rows, lines = [], []
    for y in range(ROWS):
        plain = "".join(screen.buffer[y][x].data or " " for x in range(COLS))
        if PRIVATE.search(plain):
            rows.append([[" " * COLS, style(screen.default_char)]])
            lines.append("")
            continue
        hide = {x for m in MASK.finditer(plain) for x in range(*m.span())}
        plain = "".join(" " if x in hide else ch for x, ch in enumerate(plain))
        runs = []
        for x in range(COLS):
            c = screen.buffer[y][x]
            ch, s = " " if x in hide else c.data or " ", style(c)
            if runs and runs[-1][1] == s:
                runs[-1][0] += ch
            else:
                runs.append([ch, s])
        rows.append(runs)
        lines.append(plain.rstrip())
    return {"name": st["name"], "key": st.get("key"), "type": st.get("type"), "text": "\n".join(lines).rstrip("\n"), "rows": rows}


shots = []
pump(25, least=6, settle=2)
if "I trust this folder" in text():          # a person answers this one, never the script
    os.write(fd, b"\x1b")
    sys.exit(f"{conf['cwd']} is not trusted yet: run claude there once by hand and choose Yes")
shots.append(grab({"name": "launch"}))
print("== launch", shots[-1]["text"], sep="\n", file=sys.stderr)
for st in conf["steps"]:
    if "type" in st:
        for ch in st["type"]:
            os.write(fd, ch.encode())
            pump(0.3, least=0.03, settle=0.03)
        pump(3)
    else:
        os.write(fd, KEYS.get(st["key"], st["key"].encode()))
        pump(st.get("wait", 8), least=st.get("least", 1.5), settle=st.get("settle", 1.5), until=st.get("until"))
    shots.append(grab(st))
    print("==", st["name"], file=sys.stderr)
    print(shots[-1]["text"], file=sys.stderr)
os.write(fd, b"\x03"); pump(1); os.write(fd, b"\x03"); pump(2)
try:
    os.kill(pid, 9)
except ProcessLookupError:
    pass
print(json.dumps({"cols": COLS, "rows": ROWS, "styles": styles, "screens": shots}, ensure_ascii=False))
