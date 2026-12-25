#!/usr/bin/env python3
"""Virtual PCs on os-lab: one alone for anything timed, both together (PC_DISPLAY and PC_TOGETHER=1) for the rest. Driven and watched from outside the guest.

  pc.py start NAME [--ram 8] [--no-tpm] [--usb IMG] [--cd ISO ...]   NAME is win or mint; its disk is made on first use
  pc.py stop NAME [--hard] | shot NAME OUT.png | snap NAME TAG | revert NAME TAG

Same board for both: q35, 4 vCPU of the host's own type, UEFI with Secure Boot, TPM 2.0 unless --no-tpm, an 80 GB NVMe
disk, an Intel e1000e network card, a standard VGA screen at 1920x1080, a USB tablet for the pointer."""
import argparse, json, os, shutil, socket, subprocess, time
from pathlib import Path

VM = Path("/lab/vm")
TPM = Path("/home/lab/tpm")  # Ubuntu's AppArmor profile lets swtpm write only under the home folder
MAC = {"win": "52:54:00:77:00:11", "mint": "52:54:00:77:00:12"}
W, H = map(int, os.environ.get("PC_RES", "1920x1080").split("x"))  # the installers are filmed at 1280x720, where their small windows fill the picture
DISPLAY = os.environ.get("PC_DISPLAY") or f":{H}"   # two PCs at once need two screens


def sh(*a, **k):
    return subprocess.run([str(x) for x in a], check=k.pop("check", True), capture_output=True, text=True, **k)


class Qmp:
    def __init__(self, name):
        self.name = name
        self.s = socket.socket(socket.AF_UNIX)
        self.s.settimeout(30)   # a PC stuck while quitting never answers; without this the film waits for ever
        self.s.connect(str(VM / name / "qmp"))
        self.f = self.s.makefile("rw")
        self.events = []   # (moment, name): RESET is a restart
        self.f.readline()
        self("qmp_capabilities")

    def __call__(self, cmd, **args):
        self.f.write(json.dumps({"execute": cmd, "arguments": args}) + "\n")
        self.f.flush()
        while True:
            r = json.loads(self.f.readline())
            if "error" in r:
                raise RuntimeError(f"{cmd}: {r['error']}")
            if "return" in r:
                return r["return"]
            if "event" in r:
                self.events.append((time.time(), r["event"]))

    def move(self, x, y):
        self("input-send-event", events=[{"type": "abs", "data": {"axis": a, "value": int(v * 32767 / m)}} for a, v, m in (("x", x, W), ("y", y, H))])

    def button(self, down, b="left"):
        self("input-send-event", events=[{"type": "btn", "data": {"down": down, "button": b}}])

    def click(self, x=None, y=None, b="left", n=1):
        if x is not None:
            self.move(x, y)
            time.sleep(0.05)
        for _ in range(n):
            self.button(True, b); time.sleep(0.05); self.button(False, b); time.sleep(0.09)

    def keys(self, *names):
        self("send-key", keys=[{"type": "qcode", "data": n} for n in names])

    def text(self, s, gap=0.05):
        named = {" ": "spc", "\n": "ret", "-": "minus", ".": "dot", "/": "slash", ",": "comma", ";": "semicolon", "'": "apostrophe", "=": "equal", "\\": "backslash", "[": "bracket_left", "]": "bracket_right", "`": "grave_accent"}
        shift = dict(zip('!@#$%^&*()_+:"<>?|~{}', ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "minus", "equal", "semicolon", "apostrophe", "comma", "dot", "slash", "backslash", "grave_accent", "bracket_left", "bracket_right"]))
        for c in s:
            if c in shift:
                self.keys("shift", shift[c])
            elif c.isupper():
                self.keys("shift", c.lower())
            else:
                self.keys(named.get(c, c))
            time.sleep(gap)

    def pull_stick(self):
        """Takes the USB stick out."""
        self("device_del", id="usbstick")

    def shot(self, out):
        self("screendump", filename=str(out), format="png")


def running(name):
    try:
        Qmp(name)
        return True
    except (OSError, ValueError):
        return False


def start(name, ram=8, tpm=True, usb=None, cds=(), film=True):
    d = VM / name
    d.mkdir(parents=True, exist_ok=True)
    for other in MAC:
        if running(other) and (other == name or not os.environ.get("PC_TOGETHER")):
            raise SystemExit(f"{other} is running: one PC at a time")
    disk, nvram = d / "disk.qcow2", d / "nvram.fd"
    if not disk.exists():
        sh("qemu-img", "create", "-f", "qcow2", disk, "80G")
    if not nvram.exists():
        shutil.copy("/usr/share/OVMF/OVMF_VARS_4M.ms.fd", nvram)
    a = ["qemu-system-x86_64", "-name", name, "-machine", "q35,accel=kvm,smm=on", "-global", "driver=cfi.pflash01,property=secure,value=on",
         "-cpu", "host,hv_relaxed,hv_vapic,hv_spinlocks=0x1fff,hv_time", "-smp", "4,sockets=1,cores=4", "-m", f"{ram}G", "-rtc", "base=utc",
         "-drive", "if=pflash,format=raw,unit=0,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.ms.fd", "-drive", f"if=pflash,format=raw,unit=1,file={nvram}",
         "-drive", f"id=ssd,if=none,file={disk},format=qcow2,cache=none,aio=native,discard=unmap", "-device", "nvme,drive=ssd,serial=PCDISK1,bootindex=2",
         "-netdev", f"tap,id=n,ifname=tap-{name},script=no,downscript=no", "-device", f"e1000e,netdev=n,mac={MAC[name]}",
         "-device", f"VGA,vgamem_mb=64,xres={W},yres={H},edid=on", "-device", "qemu-xhci", "-device", "usb-tablet", "-device", "usb-kbd",
         "-device", "ich9-intel-hda", "-audiodev", "none,id=snd", "-device", "hda-duplex,audiodev=snd", "-qmp", f"unix:{d}/qmp,server,nowait", "-pidfile", d / "pid"]
    if tpm:
        (TPM / name).mkdir(parents=True, exist_ok=True)
        sh("swtpm", "socket", "--tpm2", "--tpmstate", f"dir={TPM}/{name}", "--ctrl", f"type=unixio,path={TPM}/{name}.sock", "--daemon", "--terminate")
        a += ["-chardev", f"socket,id=tpm,path={TPM}/{name}.sock", "-tpmdev", "emulator,id=t0,chardev=tpm", "-device", "tpm-crb,tpmdev=t0"]
    if usb:
        a += ["-drive", f"id=stick,if=none,file={usb},format=raw,readonly=on", "-device", "usb-storage,id=usbstick,drive=stick,removable=on,bootindex=1"]
    for i, cd in enumerate(cds):
        a += ["-drive", f"id=cd{i},if=none,file={cd},media=cdrom,readonly=on", "-device", f"ide-cd,drive=cd{i},bus=ide.{i}" + (",bootindex=1" if i == 0 and not usb else "")]
    if film:
        if sh("pgrep", "-f", f"Xvfb {DISPLAY} ", check=False).returncode:
            subprocess.Popen(["Xvfb", DISPLAY, "-screen", "0", f"{W}x{H}x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            time.sleep(1)
        # without a window manager the PC's window never fills the screen; a second openbox on the same screen just exits
        subprocess.Popen(["openbox"], env={**os.environ, "DISPLAY": DISPLAY}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        time.sleep(1)
        a += ["-display", "sdl,show-cursor=off", "-full-screen"]
    else:
        a += ["-display", "none"]
    log = open(d / "qemu.log", "ab")
    subprocess.Popen([str(x) for x in a], env={"DISPLAY": DISPLAY, "PATH": "/usr/bin:/bin", "HOME": "/home/lab"}, stdout=log, stderr=log, start_new_session=True)
    for _ in range(50):
        if running(name):
            return Qmp(name)
        time.sleep(0.1)
    raise SystemExit("did not start:\n" + (d / "qemu.log").read_text()[-900:])


def off(name):
    for _ in range(100):
        if not running(name):
            return
        time.sleep(0.1)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("do", choices=["start", "stop", "shot", "snap", "revert"])
    p.add_argument("name", choices=list(MAC))
    p.add_argument("arg", nargs="?")
    p.add_argument("--ram", type=int, default=8); p.add_argument("--no-tpm", action="store_true"); p.add_argument("--usb"); p.add_argument("--cd", action="append", default=[]); p.add_argument("--hard", action="store_true")
    o = p.parse_args()
    d = VM / o.name
    if o.do == "start":
        start(o.name, o.ram, not o.no_tpm, o.usb, o.cd); print("started", o.name)
    elif o.do == "stop":
        Qmp(o.name)("quit" if o.hard else "system_powerdown")
        if o.hard: off(o.name)
    elif o.do == "shot":
        Qmp(o.name).shot(o.arg)
    else:
        if running(o.name):
            raise SystemExit("switch the PC off first")
        t = d / "snaps" / o.arg
        if o.do == "snap":
            t.mkdir(parents=True)
            sh("qemu-img", "snapshot", "-c", o.arg, d / "disk.qcow2")
            sh("cp", d / "nvram.fd", t)
            if (TPM / o.name).exists(): sh("cp", "-r", TPM / o.name, t / "tpm")
        else:
            sh("qemu-img", "snapshot", "-a", o.arg, d / "disk.qcow2")
            sh("cp", t / "nvram.fd", d)
            if (t / "tpm").exists(): sh("rm", "-rf", TPM / o.name); sh("cp", "-r", t / "tpm", TPM / o.name)
