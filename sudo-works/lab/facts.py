"""Adds to demo_output.json what type.py doesn't type: the virtual PC's screens (read off rescue.py's frames), two checks, and other people's pages with their address."""
import json, subprocess
from pathlib import Path
P = Path(__file__).resolve().parents[1] / "demo_output.json"; D = json.loads(P.read_text())
PC = "the virtual PC, Ubuntu 26.04 (filmed: clips/break.mp4, clips/rescue.mp4)"
def pc(k, cmd, out, note=""): D[k] = {"cmd": cmd, "out": out, "machine": PC, **({"note": note} if note else {})}
def src(k, title, out, url): D[k] = {"cmd": title, "out": out, "source": url}
MSG = "sudo: sudo must be owned by uid 0 and have the setuid bit set"
pc("pc_ok", "you@laptop:~$ sudo whoami", "[sudo: authenticate] Password:\nroot"); pc("pc_cut", "you@laptop:~$ sudo chmod u-s /usr/bin/sudo", ""); pc("pc_no", "you@laptop:~$ sudo whoami", MSG); pc("pc_no2", "you@laptop:~$ sudo chmod u+s /usr/bin/sudo", MSG)
pc("pc_grub", "boot menu", "Ubuntu\nAdvanced options for Ubuntu\n  Ubuntu, with Linux 7.0.0-48-generic (recovery mode)"); pc("pc_menu", "Recovery Menu", "resume  Resume normal boot\nroot  Drop to root shell prompt\nPress Enter for system maintenance", "root has no password on this machine, so it only asks for Enter")
pc("pc_who", "root@laptop:~# whoami", "root"); pc("pc_fix", "root@laptop:~# chmod u+s /usr/bin/sudo", "", "no sudo, no password typed; then a restart"); pc("pc_back", "you@laptop:~$ sudo whoami   (after the restart)", "[sudo: authenticate] Password: *********\nroot")
def deb(c): return subprocess.run(["docker", "exec", "debian", "bash", "-c", c], capture_output=True, text=True).stdout.strip()
def you(k, c): D[k] = {"cmd": f"you@laptop$ {c}", "out": subprocess.run(["docker", "exec", "-u", "you", "-w", "/home/you", "debian", "bash", "-c", c], capture_output=True, text=True).stdout.strip(), "machine": "debian", "asked": False}
you("cat_ok", "cat /etc/hostname"); you("echo", "echo 'Welcome back'")
IMG = subprocess.run(["docker", "inspect", "debian", "--format", "{{.Config.Image}}"], capture_output=True, text=True).stdout.strip()
D["motd_ls"] = {"cmd": "you@laptop$ ls -l /etc/motd   (before anything was written to it)", "out": subprocess.run(["docker", "run", "--rm", "--entrypoint", "ls", IMG, "-l", "/etc/motd"], capture_output=True, text=True).stdout.strip(), "machine": "debian, fresh"}
assert "root root" in D["motd_ls"]["out"]
assert D["cat_ok"]["out"] == "laptop" and D["echo"]["out"] == "Welcome back"
D["chmod777"] = {"cmd": "cp -p /usr/bin/sudo /tmp/s; ls -l /tmp/s; chmod 777 /tmp/s; ls -l /tmp/s   (as root, on a copy)", "out": deb("cp -p /usr/bin/sudo /tmp/s; ls -l /tmp/s; chmod 777 /tmp/s; ls -l /tmp/s; rm /tmp/s"), "machine": "debian"}
assert "-rwsr-xr-x" in D["chmod777"]["out"] and "-rwxrwxrwx" in D["chmod777"]["out"], D["chmod777"]
D["loc"] = {"cmd": "find sudo-1.9.16p2 (Debian 13's source; no tests, no bundled zlib or protobuf) -name '*.[chly]' | xargs cat | wc -l", "out": "142948"}
D["stack"] = {"cmd": "142,948 lines at 5 lines a sheet; ordinary 80 g office paper is about 0.1 mm thick", "out": "28,590 sheets, about 2.86 metres; a standard door is about 2 metres"}
src("src_patent", "US patent 4,135,240, Protection of data file contents", "Inventor: Dennis M. Ritchie. Assignee: Bell Telephone Laboratories. Filed: Jul. 9, 1973. Date: Jan. 16, 1979. Abstract: 'An additional access control bit is added to each executable file. When this bit is set to one, the identification of the current user is changed to that of the owner of the executable file.' FIG. 1A shows six files, each with a box SUID BIT; five are 0 and the file PROLL's is 1.", "https://patents.google.com/patent/US4135240A/en")
src("src_unix", "Dennis Ritchie", "Ken Thompson and Dennis Ritchie created Unix at Bell Labs. Linux follows Unix's design.", "https://en.wikipedia.org/wiki/Dennis_Ritchie")
src("src_insults", "sudo's own ChangeLog, 1993-11-28", "added insults", "the ChangeLog file inside sudo 1.9.16p2, https://www.sudo.ws/dist/")
src("src_2001", "2001: A Space Odyssey (1968)", "HAL 9000: 'I'm sorry, Dave. I'm afraid I can't do that.'", "https://en.wikipedia.org/wiki/HAL_9000")
src("src_askubuntu", "Ask Ubuntu: '/usr/bin/sudo must be owned by uid 0 and have the setuid bit set' (Stack Exchange API, 2026-12-26)", "679,248 views", "https://askubuntu.com/questions/452860/usr-bin-sudo-must-be-owned-by-uid-0-and-have-the-setuid-bit-set")
src("src_visudo", "man visudo", "visudo locks the sudoers file against multiple simultaneous edits, performs basic validity checks, and checks for syntax errors before installing the edited file", "https://www.sudo.ws/docs/man/visudo.man/")
P.write_text(json.dumps(D, indent=1, ensure_ascii=False) + "\n"); print(len(D), D["chmod777"]["out"])
