#!/usr/bin/env python3
"""Types the lab's commands into a real shell on a real Linux machine (kernel 6.18, 4 processors) and saves each with what came back: ../demo_output.json. Run as root: python3 type.py"""
import json, os, re, subprocess, time
from pathlib import Path
import pexpect

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "demo_output.json"
D = json.loads(OUT.read_text()) if OUT.exists() else {}
HOME = Path("/home/you")


def sh(c): return subprocess.run(["bash", "-c", c], capture_output=True, text=True).stdout.strip()


def clean(s):
    s = re.sub(r"\x1b\][^\x07\x1b]*(\x07|\x1b\\)|\x1b\[[0-9;?]*[A-Za-z]", "", s)
    return s.replace("\r\n", "\n").replace("\r", "").strip("\n")


class Shell:
    P = r"you@laptop:~\$ $"

    def __init__(self):
        self.p = pexpect.spawn("su", ["-", "you", "-s", "/bin/bash"], encoding="utf8", dimensions=(60, 160)); self.p.expect(r"[$#] $")
        self.p.sendline("PS1='you@laptop:~$ '; bind 'set enable-bracketed-paste off'; clear"); self.p.expect(self.P); time.sleep(0.2); self.p.expect([self.P, pexpect.TIMEOUT], timeout=0.4)

    def run(self, key, cmd, note=None, wait=30):
        self.p.sendline(cmd); self.p.expect_exact(cmd[-50:]); self.p.expect(self.P, timeout=wait); got = clean(self.p.before)
        D[key] = {"cmd": f"you@laptop$ {cmd}", "out": got, **({"note": note} if note else {})}; return got


if sh("id -u you") == "": sh("useradd -m -s /bin/bash you; echo 'you ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/you")
for f in ("hello.c", "grab.c", "gaps.c", "same.c", "greedy.c", "busy.c", "report.py"): (HOME / f).write_text((HERE / f).read_text())
(HOME / "notes.txt").write_text("buy milk\n"); sh("chown -R you /home/you; ulimit -c 0")
y = Shell(); z = Shell()
y.run("hello_code", "cat hello.c")
for p in ("hello", "grab", "gaps", "same", "greedy", "busy"): y.run(f"build_{p}", f"gcc -w {p}.c -o {p}")
y.run("hello", "./hello")
y.run("hello_strace", "strace ./hello")
y.run("hello_count", "strace -c ./hello")
y.run("grab_code", "cat grab.c")
y.run("grab", "./grab")
y.run("grab_after", "echo still here")
y.run("grab_log", "sudo dmesg | tail -1")
# --- who does the work while a program only adds numbers
y.run("busy_time", "time timeout 3 ./busy", note="busy adds one to a number, forever; timeout ends it after 3 seconds")
# --- the alarm, counted on the processor where busy runs
y.p.sendline("taskset -c 1 timeout 6 ./busy"); time.sleep(1)
def loc(): return int(z.run("alarm_read", "grep LOC /proc/interrupts").split()[2])
import re as _re
c = subprocess.run(["bash", "-c", "a=$(awk '/LOC:/{print $3}' /proc/interrupts); sleep 3; b=$(awk '/LOC:/{print $3}' /proc/interrupts); echo $a $b"], capture_output=True, text=True).stdout.split()
D["alarm"] = {"cmd": "timer interrupts on processor 1 (LOC in /proc/interrupts), read twice, 3 seconds apart, while busy runs there", "out": f"{c[0]} then {c[1]}: {int(c[1]) - int(c[0])} in 3 seconds"}
y.p.expect(Shell.P, timeout=15)
y.run("alarm_hz", "zcat /proc/config.gz | grep ^CONFIG_HZ=")
# --- a program that watches the clock
y.run("gaps_alone", "taskset -c 1 ./gaps", note="taskset keeps it on one processor")
z.p.sendline("taskset -c 1 ./busy"); time.sleep(0.6)
y.run("gaps_rival", "taskset -c 1 ./gaps", note="busy is running on the same processor in the other terminal")
z.p.sendintr(); z.p.expect(Shell.P)
# --- one address, two programs
y.p.sendline("./same 42"); time.sleep(1.0); z.p.sendline("./same 7"); y.p.expect(r"\n" + Shell.P, timeout=15); a = clean(y.p.before); z.p.expect(r"\n" + Shell.P, timeout=15); b = clean(z.p.before)
D["same_42"] = {"cmd": "you@laptop$ ./same 42", "out": a.split("./same 42")[-1].strip("\n"), "note": "terminal 1; waits 3 seconds between writing and reading"}; D["same_7"] = {"cmd": "you@laptop$ ./same 7", "out": b.split("./same 7")[-1].strip("\n"), "note": "terminal 2, started 1 second later, while the first is still waiting"}
# --- where that address really is, asked of the kernel (needs root)
ps = [subprocess.Popen(["/home/you/same", n, "5"], stdout=subprocess.DEVNULL) for n in ("42", "7")]; time.sleep(3.6); fr = []
for p in ps:
    with open(f"/proc/{p.pid}/pagemap", "rb") as f: f.seek(0x500000 // 4096 * 8); fr.append(int.from_bytes(f.read(8), "little") & ((1 << 55) - 1))
D["same_frames"] = {"cmd": "/proc/<pid>/pagemap for address 0x500000 in both programs (as root)", "out": f"program with 42: real memory page {fr[0]}\nprogram with 7: real memory page {fr[1]}"}; assert fr[0] != fr[1] and all(fr)
y.run("greedy", "./greedy")
y.run("memory", "free -h --si | head -2")
# --- files
y.run("note_cat", "cat notes.txt")
sh("sync"); time.sleep(0.5)
y.run("note_where", "sudo filefrag -v notes.txt")
blk = int(re.search(r"0:\s+0\.\.\s+0:\s+(\d+)", D["note_where"]["out"]).group(1)); dev = sh("df --output=source /home/you | tail -1")
y.run("note_block", f"sudo dd if={dev} bs=4096 skip={blk} count=1 status=none | head -1", note="reads that block straight from the disk, with no file name")
y.run("uptime_ls", "ls -l /proc/uptime"); y.run("uptime_1", "cat /proc/uptime"); time.sleep(1.5); y.run("uptime_2", "cat /proc/uptime")
# --- a program that hangs
sh("ip addr show dev lo | grep -q 10.0.0.1 || true; iptables -I OUTPUT -d 10.0.0.9 -j DROP")
y.p.sendline("python3 report.py"); y.p.expect("report..."); time.sleep(2)
z.p.sendline("sudo strace -p $(pgrep -f report.py)"); time.sleep(2.5); z.p.sendintr(); z.p.expect(r"\n" + Shell.P, timeout=8); D["hang"] = {"cmd": "you@laptop$ python3 report.py", "out": "Building your report...", "note": "nothing answers at 10.0.0.9, so it waits"}
D["hang_strace"] = {"cmd": "you@laptop$ sudo strace -p $(pgrep -f report.py)", "out": clean(z.p.before).split("report.py)")[-1].strip("\n")}
y.p.sendintr(); y.p.expect(Shell.P); sh("iptables -D OUTPUT -d 10.0.0.9 -j DROP")
y.run("report_code", "cat report.py")
D["machine"] = {"cmd": "uname -sr; nproc", "out": sh("uname -sr; nproc")}
OUT.write_text(json.dumps(D, indent=1, ensure_ascii=False) + "\n")
for k, v in D.items(): print(f"--- {k}: {v['cmd']}\n{v['out'][-900:]}")
