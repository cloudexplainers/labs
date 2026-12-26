"""Types the compose-file step into a real bash and a real GNU nano on Ubuntu 24.04 and records the terminal's cells after
each key (pyte is the terminal emulator). Run by nano.sh, which writes tui.json. A step has "type" (keys one at a time),
"paste" (a file, as one bracketed paste) or "key".
"""
import fcntl
import json
import os
import pty
import select
import struct
import sys
import termios
import time

import pyte

COLS, ROWS = int(os.environ.get("COLS", 74)), int(os.environ.get("ROWS", 22))
SETTLE, MIN, MAX = 0.7, 1.0, 6.0
KEYS = {"enter": b"\r", "esc": b"\x1b", "space": b" ", "down": b"\x1b[B", "up": b"\x1b[A", "tab": b"\t", "^O": b"\x0f", "^X": b"\x18"}

steps = json.load(open(sys.argv[1]))
screen = pyte.Screen(COLS, ROWS)
stream = pyte.ByteStream(screen)
pid, fd = pty.fork()
if pid == 0:
    fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", ROWS, COLS, 0, 0))
    os.environ.update(TERM="xterm-256color", HOME="/home/you", PS1="\\u@\\h:\\w\\$ ")
    os.chdir("/home/you")
    os.execvp("bash", ["bash", "--norc", "--noprofile"])
fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", ROWS, COLS, 0, 0))


def pump(most=MAX, least=MIN):
    start = last = time.time()
    while True:
        now = time.time()
        if now - start >= most or (now - start >= least and now - last >= SETTLE):
            return
        if select.select([fd], [], [], 0.05)[0]:
            try:
                data = os.read(fd, 65536)
            except OSError:
                return
            if data:
                stream.feed(data)
                last = time.time()


styles, index = [], {}


def style(c):
    s = (c.fg, c.bg, bool(c.bold), bool(c.reverse))
    if s not in index:
        index[s] = len(styles)
        styles.append(list(s))
    return index[s]


def grab(step):
    rows = []
    for y in range(ROWS):
        line, runs = screen.buffer[y], []
        for x in range(COLS):
            c = line[x]
            ch, st = c.data or " ", style(c)
            if runs and runs[-1][1] == st:
                runs[-1][0] += ch
            else:
                runs.append([ch, st])
        rows.append(runs)
    text = "\n".join(l.rstrip() for l in screen.display).rstrip("\n")
    return {"name": step["name"], "key": step.get("key"), "type": step.get("type"), "text": text, "rows": rows}


shots = []
pump(most=8, least=3)
shots.append(grab({"name": "prompt"}))
for st in steps:
    if "type" in st:
        for ch in st["type"]:
            os.write(fd, ch.encode())
            pump(most=0.4, least=0.08)
    elif "paste" in st:
        os.write(fd, b"\x1b[200~" + open(st["paste"], "rb").read().rstrip(b"\n") + b"\x1b[201~")
    else:
        os.write(fd, KEYS.get(st["key"], st["key"].encode()))
    pump(most=st.get("wait", MAX))
    shots.append(grab(st))
os.write(fd, b"\x04")
pump(most=3)
os.waitpid(pid, 0)
print(json.dumps({"cols": COLS, "rows": ROWS, "styles": styles, "screens": shots}))
