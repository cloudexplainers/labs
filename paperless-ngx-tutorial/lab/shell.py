"""One real interactive bash in a pty, typed into like a viewer would. Each step's screen text goes to demo_output.json.
   s = Shell("you"); s.run("docker ps"); s.save("ps", "docker ps")"""
import json, re, time
from pathlib import Path
import pexpect, pyte
DEMO = Path(__file__).resolve().parents[1] / "demo_output.json"


class Shell:
    def __init__(self, user="you", host="server", cols=110, rows=900):
        self.p = pexpect.spawn("su", ["-", user], encoding="utf-8", dimensions=(rows, cols), timeout=900)
        self.cols, self.rows, self.prompt = cols, rows, f"{user}@{host}:"
        self.p.expect(r"[$#] "); self.p.sendline(rf"export PS1='{user}@{host}:\w$ ' PAGER=cat HISTFILE=; clear"); time.sleep(.5); self.p.expect(r"\$ $", timeout=10); self.buf = ""

    def _screen(self, raw):
        sc = pyte.HistoryScreen(self.cols, self.rows, history=5000); pyte.Stream(sc).feed(raw)
        return "\n".join(l.rstrip() for l in sc.display).strip("\n")

    def run(self, cmd, answers=(), timeout=900, secret=()):
        """answers: [(what the program asks, what we type)]. Returns the screen text after the command line."""
        t = time.time(); self.p.sendline(cmd); raw = ""
        for ask, reply in answers:
            self.p.expect(ask, timeout=timeout); raw += self.p.before + self.p.after; time.sleep(.15); self.p.sendline(reply)
        self.p.expect(re.escape(self.prompt) + r"[^\r\n]*\$ $", timeout=timeout); raw += self.p.before
        self.secs = time.time() - t; Path('/tmp/raw.txt').write_text(raw); self.out = self._screen(raw).split("\n", 1)[1] if "\n" in self._screen(raw) else ""
        return self.out


def save(key, cmd, out, **kw):
    d = json.loads(DEMO.read_text()) if DEMO.exists() else {}
    d[key] = {"cmd": cmd, "out": out, **kw}; DEMO.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print(f"== {key}: {cmd}\n{out[:1500]}\n")
