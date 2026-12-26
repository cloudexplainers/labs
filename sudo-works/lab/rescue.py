"""Takes the s off sudo on a real Ubuntu 26.04 virtual PC, then rescues it through the recovery menu, and films both (frames + film.json, cut by rescue_clips.py)."""
import shutil, sys, time
from pc import *
from PIL import Image, ImageChops
shutil.copy(f'{WORK}/ready.qcow2',f'{WORK}/w.qcow2'); shutil.rmtree(f'{WORK}/film',ignore_errors=True)
v=VM(f'{WORK}/w.qcow2','film')
def still(need=2.0, cap=90, skipbottom=False):
    """wait until the picture has not changed for `need` seconds (a blinking cursor is allowed)"""
    t=time.time(); last=None; since=time.time()
    while time.time()-t<cap:
        p=v.dir/v.frames[-1][1]
        try: im=Image.open(p).convert('L').resize((320,180))
        except Exception: time.sleep(.1); continue
        if last is not None and ImageChops.difference(im,last).histogram()[40:] and sum(ImageChops.difference(im,last).histogram()[40:])>12: since=time.time()
        last=im
        if time.time()-since>need: return
        time.sleep(.15)
def login_ready(cap=100):
    t=time.time(); ok=0
    while time.time()-t<cap:
        try: im=Image.open(v.dir/v.frames[-1][1]).convert('L')
        except Exception: time.sleep(.2); continue
        lit=[sum(im.crop((0,y,1280,y+32)).histogram()[90:]) for y in range(0,704,32)]
        rows=[i for i,x in enumerate(lit) if x>150]
        ok=ok+1 if rows and len(rows)<=4 and max(rows)<=5 and len(rows)>=2 else 0
        if ok>8: return
        time.sleep(.25)
def blue(cap=100):
    t=time.time()
    while time.time()-t<cap:
        try: p=Image.open(v.dir/v.frames[-1][1]).convert('RGB').getpixel((6,6))
        except Exception: p=(0,0,0)
        if p[2]>120 and p[0]<60: time.sleep(1.5); return
        time.sleep(.3)
v.film(); time.sleep(1.5); v.key('ret'); login_ready(); time.sleep(3)
v.mark('login'); v.type('you\n',.1); time.sleep(2.5); v.type('tulips-42\n',.1); still(2.5)
v.type('clear\n',.08); still(1)
def cmd(id_, c, pw=False, hold=1.5):
    v.mark(id_); v.type(c,.075); time.sleep(.35); v.mark(id_+'_enter'); v.key('ret'); time.sleep(1.2)
    if pw: v.type('tulips-42',.09); time.sleep(.3); v.key('ret')
    still(1.3); v.mark(id_+'_done'); time.sleep(hold)
cmd('b_ok','sudo whoami',True); cmd('b_cut','sudo chmod u-s /usr/bin/sudo'); cmd('b_no','sudo whoami'); cmd('b_no2','sudo chmod u+s /usr/bin/sudo',hold=2.5)
v.q('system_reset'); v.mark('reset'); time.sleep(4); still(.8,8); v.mark('grub'); time.sleep(.8)
v.key('down'); v.mark('adv'); time.sleep(1.2); v.key('ret'); time.sleep(1); v.key('down'); v.mark('rec'); time.sleep(1.4); v.key('ret'); v.mark('boot')
blue(); v.mark('menu'); time.sleep(1.5)
for _ in range(6): v.key('down'); time.sleep(.22)
v.mark('root'); time.sleep(1.5); v.key('ret'); time.sleep(1.5); still(1.5); v.shot('x1.png'); v.key('ret'); time.sleep(1); still(1.5); v.mark('shell'); v.shot('x2.png')
cmd('r_who','whoami'); cmd('r_fix','chmod u+s /usr/bin/sudo'); v.shot('x3.png')
cmd('r_reboot','sync; reboot -f'); v.mark('reset2'); time.sleep(9); v.key('ret'); time.sleep(4); login_ready(); time.sleep(3)
v.mark('login2'); v.type('you\n',.1); time.sleep(2.5); v.type('tulips-42\n',.1); still(2.5); v.type('clear\n',.08); still(1)
cmd('w_ok','sudo whoami',True,2.5); v.cut(); v.p.kill()
print([(a,round(t,1)) for a,t in v.events], len(v.frames))
