"""Films the Mint desktop on display :9 and drives it like a person would. Every action's moment and box goes to <name>.track.json."""
import json, subprocess, time, os, sys
from pathlib import Path
from Xlib import display, X, XK
from Xlib.ext import xtest
os.environ['DISPLAY']=':9'
OUT=Path('/tmp/lab/clips'); OUT.mkdir(exist_ok=True)
D=display.Display(':9'); S=2   # desktop scale: boxes are given in 1440x810 desktop points
def sh(c,bg=False):
    if bg: subprocess.run(['docker','exec','-d','mint','bash','/lab/x.sh',c]); return ''
    return subprocess.run(['docker','exec','mint','bash','/lab/x.sh',c],capture_output=True,text=True).stdout.strip()
def pos():
    p=D.screen().root.query_pointer(); return p.root_x,p.root_y
def move(x,y,secs=None):
    x0,y0=pos(); x1,y1=x*S,y*S; dist=((x1-x0)**2+(y1-y0)**2)**.5; secs=secs if secs is not None else min(.9,.28+dist/3200); n=max(2,int(secs*60)); t0=time.time()
    for i in range(1,n+1):
        u=i/n; e=u*u*u*(u*(6*u-15)+10); xtest.fake_input(D,X.MotionNotify,x=round(x0+(x1-x0)*e),y=round(y0+(y1-y0)*e)); D.sync()
        d=t0+secs*u-time.time()
        if d>0: time.sleep(d)
def button(b,down): xtest.fake_input(D,X.ButtonPress if down else X.ButtonRelease,b); D.sync()
def press(n=1,b=1):
    for i in range(n): button(b,1); time.sleep(.05); button(b,0); time.sleep(.07)
def key(*k): subprocess.run(['xdotool','key',*k])
def typ(t,delay=60): subprocess.run(['xdotool','type','--delay',str(delay),t])
def shot(n,scale='50%'): subprocess.run(['import','-window','root','-resize',scale,f'/tmp/lab/{n}.png'])
class Film:
    def __init__(s,name,fps=30):
        s.name=name; s.ev=[]; s.raw=f'/tmp/lab/raw/{name}.mkv'; s.log=open(f'/tmp/lab/raw/{name}.log','w')
        s.p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-progress','pipe:1','-f','x11grab','-draw_mouse','1','-framerate',str(fps),'-video_size','2880x1620','-i',':9','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p',s.raw],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=s.log,text=True)
        for l in s.p.stdout:
            if l.startswith('frame=') and int(l.split('=')[1])>0: break
        os.set_blocking(s.p.stdout.fileno(),False); s.t0=time.time()-.1; time.sleep(.5)
    def t(s): return round(time.time()-s.t0,3)
    def mark(s,i,box,do='mark'): x,y,w,h=box; t=s.t(); s.ev.append(dict(id=i,do=do,t=t,end=t,box=list(box),x=x+w/2,y=y+h/2,around=[]))
    def click(s,i,box,n=1,b=1,wait=.6,secs=None): x,y,w,h=box; move(x+w/2,y+h/2,secs); time.sleep(.18); s.mark(i,box,'click'); press(n,b); time.sleep(wait)
    def type(s,i,box,text,delay=60,wait=.4): s.mark(i,box,'type'); typ(text,delay); s.ev[-1]['end']=s.t(); time.sleep(wait)
    def drag(s,i,a,b,secs=.9,wait=.5): move(*a); time.sleep(.15); s.mark(i,[a[0]-10,a[1]-10,20,20],'drag'); button(1,1); time.sleep(.12); move(*b,secs); time.sleep(.12); button(1,0); s.ev[-1]['end']=s.t(); time.sleep(wait)
    def done(s,tail=.6):
        time.sleep(tail); s.p.stdin.write('q'); s.p.stdin.flush(); s.p.wait(30)
        d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',s.raw],capture_output=True,text=True).stdout)
        (OUT/f'{s.name}.track.json').write_text(json.dumps(dict(version=1,clip=s.name+'.mp4',viewport=[1440,810],duration_s=round(d,3),events=s.ev),indent=1)+'\n')
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',s.raw,'-vf',f'fps={min(5,24/d):.4f},scale=480:-1,tile=4x6','-frames:v','1',f'/tmp/lab/raw/{s.name}.sheet.jpg'])
        print(s.name,round(d,1),'wall',s.t(),[(e['id'],e['t']) for e in s.ev],flush=True)
