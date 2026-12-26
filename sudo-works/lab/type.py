#!/usr/bin/env python3
"""Types the lab's commands into real interactive shells and saves every command with what came back: ../demo_output.json."""
import json, re, time, subprocess
from pathlib import Path
import pexpect

OUT = Path(__file__).resolve().parents[1] / "demo_output.json"
D = {}
PW = {"you": "tulips-42", "dave": "cactus-7"}
MY = r"""#include <unistd.h>

int main(int argc, char *argv[]) {
    setuid(0);
    execvp(argv[1], argv + 1);
}
"""


def clean(s):
    s = re.sub(r"\x1b\][^\x07\x1b]*(\x07|\x1b\\)", "", s)
    s = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", s)
    s = re.sub(r"[^\n]\x08", "", s.replace("\r\n", "\n").replace("\r", ""))
    return s.strip("\n")


class Shell:
    def __init__(self, box, user):
        self.u, self.box = user, box
        self.p = pexpect.spawn("docker", ["exec", "-it", "-e", "LANG=C.UTF-8", "-u", user, "-w", f"/home/{user}" if user != "root" else "/root", box, "bash", "-c", "umask 022; exec bash"], encoding="utf8", dimensions=(50, 140))
        self.p.expect(r"[$#] $"); time.sleep(0.3)

    def run(self, key, cmd, pw=None, note=None):
        """One command. pw: the password to type if sudo asks (it fails if sudo doesn't ask, or asks when pw is None)."""
        self.p.sendline(cmd); self.p.expect_exact(cmd.split("\n")[-1][-60:]); asked = False
        i = self.p.expect([r"(\[sudo[^\]]*\][^\n]*: ?)", r"\n?[a-z]+@laptop:[^$#\n]*[$#] $"], timeout=20)
        got = self.p.before
        if i == 0:
            asked = True; got += self.p.after; time.sleep(0.4)
            assert pw, (key, "sudo asked", got)
            self.p.sendline(pw); self.p.expect(r"\n?[a-z]+@laptop:[^$#\n]*[$#] $", timeout=20); got += self.p.before
        assert bool(pw) == asked, (key, "asked:", asked, clean(got))
        if key: D[key] = {"cmd": f"{self.u}@laptop$ {cmd}" if self.u != "root" else f"root@laptop# {cmd}", "out": clean(got), "machine": self.box, **({"note": note} if note else {}), "asked": asked}
        return clean(got)


def root(box, cmd):
    return subprocess.run(["docker", "exec", box, "bash", "-c", cmd], capture_output=True, text=True).stdout.strip()


y = Shell("debian", "you")
y.run("deny", "cat /etc/shadow")
y.run("id", "id")
# --- what is running while sudo waits for a password that nobody has typed
y.p.sendline("sudo whoami"); y.p.expect("password for you: "); time.sleep(0.5)
z = Shell("debian", "you")
z.run("already_root", "ps -C sudo -o user,cmd", note="sudo is waiting at its password prompt in the other terminal; nothing has been typed")
pid = root("debian", "pgrep -x sudo | head -1")
z.run("already_uid", f"grep Uid /proc/{pid}/status", note="real, effective, saved and filesystem user number of the waiting sudo")
y.p.sendline(PW["you"]); y.p.expect(r"\$ $"); D["after_pw"] = {"cmd": "you@laptop$ sudo whoami", "out": clean(y.p.before).split("\n")[0], "machine": "debian"}
y.run("allow", "sudo head -1 /etc/shadow")
y.run("ls_two", "ls -l /usr/bin/cat /usr/bin/sudo")
y.run("ls_shadow", "ls -l /etc/shadow")
# --- our own sudo
subprocess.run(["docker", "exec", "-i", "-u", "you", "debian", "bash", "-c", "cat > /home/you/mysudo.c"], input=MY, text=True)
y.run("my_code", "cat mysudo.c")
y.run("my_build", "gcc mysudo.c -o mysudo")
y.run("my_plain", "./mysudo whoami")
y.run("my_chown", "sudo chown root mysudo")
y.run("my_chmod", "sudo chmod u+s mysudo")
y.run("my_ls", "ls -l mysudo")
y.run("my_root", "./mysudo whoami")
y.run("my_door", "./mysudo head -1 /etc/shadow")
d = Shell("debian", "dave")
d.run("my_dave", "/home/you/mysudo whoami")
y.run("my_rm", "rm -f mysudo; ls mysudo")
# --- the three questions
y.run("list_line", "sudo grep '^%sudo' /etc/sudoers")
y.run("list_closed", "cat /etc/sudoers")
y.run("groups", "id -Gn")
d.run("dave_debian", "sudo whoami", pw=PW["dave"])
y.run("dave_log", "sudo journalctl -t sudo -o cat --no-pager --grep NOT")
u, du = Shell("ubuntu", "you"), Shell("ubuntu", "dave")
du.run("dave_ubuntu", "sudo whoami")
u.run("stars", "sudo whoami", pw=PW["you"])
u.run("ubuntu_version", "sudo --version")
y.run("root_locked", "sudo passwd -S root", note="L means locked: root has no usable password")
# --- the setting nobody mentions: Debian builds sudo with its insults in, switched off
subprocess.run(["docker", "exec", "-i", "debian", "bash", "-c", "cat > /etc/sudoers.d/insults; chmod 440 /etc/sudoers.d/insults"], input="Defaults insults\n", text=True)
y.run("insult_rule", "sudo cat /etc/sudoers.d/insults")
for n in range(6):
    y.run("", "sudo -k"); y.p.sendline("sudo whoami"); got = []
    for _ in range(3):
        y.p.expect("password for you: "); time.sleep(0.2); y.p.sendline("wrong"); y.p.expect(r"\r\n(.+?)\r\n", timeout=8); got.append(y.p.match.group(1))
    y.p.expect(r"\$ $"); D[f"insult_{n}"] = {"cmd": "you@laptop$ sudo whoami   (three wrong passwords)", "out": "\n".join(clean(g) for g in got), "machine": "debian"}
root("debian", "rm /etc/sudoers.d/insults")
y.run("", "sudo true", pw=PW["you"])
# --- the note sudo leaves itself, one per terminal
y.run("ticket_same", "sudo whoami")
w = Shell("debian", "you")
w.run("ticket_new", "sudo whoami", pw=PW["you"], note="a second terminal, seconds later")
y.run("ticket_file", "sudo ls -l /run/sudo/ts")
D["ticket_minutes"] = {"cmd": "man 5 sudoers (Debian 13), timestamp_timeout", "out": re.sub(r"\s+", " ", root("debian", "MANWIDTH=200 man 5 sudoers | grep -A6 '^ *timestamp_timeout'"))}
D["ticket_built"] = {"cmd": "sudo -V (as root)", "out": "\n".join(l for l in root("debian", "sudo -V").split("\n") if "timeout" in l.lower() or "ticket" in l.lower() or "timestamp" in l.lower())}
# --- the handover
y.p.sendline("sudo sleep 30"); time.sleep(1)
z.run("tree", f"ps -s {root('debian', 'ps -o sid= -p $(pgrep -xo sudo)').strip()} -o user,cmd --forest", note="the terminal where sudo sleep 30 is running")
z.run("tree_all", "ps -C bash,sudo,sleep -o user,pid,ppid,tty,cmd --forest")
y.p.sendintr(); y.p.expect(r"\$ $")
y.run("both", "sudo whoami; whoami")
y.run("trap", "sudo echo 'Welcome back' > /etc/motd")
y.run("tee", "echo 'Welcome back' | sudo tee /etc/motd")
y.run("trap_check", "cat /etc/motd")
# --- one job for dave
subprocess.run(["docker", "exec", "-i", "debian", "bash", "-c", "cat > /etc/sudoers.d/dave; chmod 440 /etc/sudoers.d/dave"], input="dave ALL=(root) /usr/bin/systemctl restart nginx\n", text=True)
y.run("rule", "sudo cat /etc/sudoers.d/dave")
y.run("rule_check", "sudo visudo -c")
d2 = Shell("debian", "dave")
d2.run("dave_restart", "sudo systemctl restart nginx", pw=PW["dave"])
d2.run("dave_active", "systemctl is-active nginx")
d2.run("dave_stop", "sudo systemctl stop nginx")
d2.run("dave_list", "sudo -l")
y.run("setuid_list", "find /usr/bin -perm -4000")
OUT.write_text(json.dumps(D, indent=1, ensure_ascii=False) + "\n")
for k, v in D.items(): print(f"--- {k}: {v['cmd']}\n{v['out']}")
