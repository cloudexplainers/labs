"""A real Ubuntu 26.04 virtual PC, driven and filmed from outside through QEMU's control channel."""
import json, socket, subprocess, time, threading, os
from pathlib import Path

WORK = os.environ.get("PC_WORK", "/tmp/vm")   # disk images and frames live here, never in the repo
KEY = {" ":"spc","-":"minus","/":"slash",".":"dot","+":"shift-equal","=":"equal","_":"shift-minus",":":"shift-semicolon","|":"shift-backslash",">":"shift-dot","\"":"shift-apostrophe","'":"apostrophe",";":"semicolon","&":"shift-7","$":"shift-4","*":"shift-8",",":"comma","\n":"ret","(":"shift-9",")":"shift-0","!":"shift-1"}
class VM:
    def __init__(s, disk, tag, extra=()):
        s.dir = Path(f"{WORK}/{tag}"); s.dir.mkdir(exist_ok=True); s.sock = str(s.dir/"q.sock"); Path(s.sock).unlink(missing_ok=True)
        s.p = subprocess.Popen(["qemu-system-x86_64","-m","2048","-smp","2","-accel","tcg,thread=multi","-drive",f"file={disk},if=virtio","-vga","none","-device","VGA,edid=on,xres=1280,yres=720","-display","none","-nic","none",*extra,"-qmp",f"unix:{s.sock},server,nowait"], stderr=open(s.dir/"err","w"))
        while not os.path.exists(s.sock): time.sleep(0.05)
        s.c = socket.socket(socket.AF_UNIX); s.c.connect(s.sock); s.f = s.c.makefile("rw"); s.f.readline(); s.lock = threading.Lock(); s.q("qmp_capabilities"); s.t0 = time.time(); s.frames = []; s.on = False; s.events = []
    def q(s, ex, **a):
        with s.lock:
            s.f.write(json.dumps({"execute": ex, **({"arguments": a} if a else {})})+"\n"); s.f.flush()
            while True:
                r = json.loads(s.f.readline())
                if "return" in r or "error" in r: return r
    def key(s, k, wait=0.05): s.q("send-key", keys=[{"type":"qcode","data":x} for x in k.split("-") ] if k != "minus" else [{"type":"qcode","data":"minus"}], **{"hold-time": 40}); time.sleep(wait)
    def type(s, t, d=0.11):
        for ch in t: s.key(KEY.get(ch) or (f"shift-{ch.lower()}" if ch.isupper() else ch), d)
    def shot(s, name): r = s.q("screendump", filename=str(s.dir/name), format="png"); return s.dir/name
    def film(s):
        s.on = True; n = [0]
        def run():
            while s.on:
                t = time.time()-s.t0; f = f"f{n[0]:05d}.ppm"; s.q("screendump", filename=str(s.dir/f)); s.frames.append((t, f)); n[0]+=1; time.sleep(max(0, 0.08-(time.time()-s.t0-t)))
        s.th = threading.Thread(target=run); s.th.start()
    def mark(s, i): s.events.append((i, time.time()-s.t0))
    def cut(s): s.on = False; s.th.join(); json.dump({"frames": s.frames, "events": s.events}, open(s.dir/"film.json","w"))
