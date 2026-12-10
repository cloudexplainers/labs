"""Types and pastes into a real `python3` prompt in a pty and prints what the terminal shows (pyte draws the screen
from the bytes the REPL writes, as any terminal would). Run inside the lab container by demo_driver.py.

Each argument is one action: `paste:<text>` (a bracketed paste, the way a terminal sends Ctrl+Shift+V), `type:<text>`
(keys typed) or `enter`. After each action the screen's text is recorded; the JSON list of screens goes to stdout.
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

ROWS, COLS = 30, 80
screen = pyte.Screen(COLS, ROWS)
stream = pyte.ByteStream(screen)
pid, fd = pty.fork()
if pid == 0:
    fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", ROWS, COLS, 0, 0))
    os.environ.update(TERM="xterm", PYTHON_COLORS="0")
    os.execvp("python3", ["python3"])


def pump(seconds):
    end = time.time() + seconds
    while time.time() < end:
        if select.select([fd], [], [], 0.1)[0]:
            try:
                stream.feed(os.read(fd, 65536))
            except OSError:
                return


def shown():
    lines = [l.rstrip() for l in screen.display]
    while lines and not lines[-1]:
        lines.pop()
    return "\n".join(lines)


pump(3)
shots = [shown()]
for a in sys.argv[1:]:
    if a == "enter":
        os.write(fd, b"\r")
    elif a.startswith("paste:"):
        os.write(fd, b"\x1b[200~" + a[6:].encode() + b"\x1b[201~")
    elif a.startswith("type:"):
        os.write(fd, a[5:].encode())
    pump(1.5)
    shots.append(shown())
os.write(fd, b"\x04")
pump(1)
print(json.dumps(shots))
