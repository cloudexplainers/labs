import sys; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
D2=display.Display(':10')
def tap(x,y): xtest.fake_input(D2,X.MotionNotify,x=x,y=y); D2.sync(); time.sleep(.15); xtest.fake_input(D2,X.ButtonPress,1); D2.sync(); time.sleep(.08); xtest.fake_input(D2,X.ButtonRelease,1); D2.sync()
move(970,151); button(1,1); move(720,120,.4); button(1,0); time.sleep(.5); move(760,560)   # centre the window
xtest.fake_input(D2,X.MotionNotify,x=400,y=1300); D2.sync()
g=open('/tmp/lab/raw/send-phone.log','w')
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','x11grab','-draw_mouse','0','-framerate','30','-video_size','824x1784','-i',':10','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p','/tmp/lab/raw/send-phone.mkv'],stdin=subprocess.PIPE,stderr=g,text=True); t1=time.time()
time.sleep(1); f=Film('send'); print('phone film started',round(f.t0-t1,2),'s before')
time.sleep(1.2); f.mark('tap',[0,0,1,1]); tap(330,720); time.sleep(2.2); f.mark('asks',[420,250,600,240]); time.sleep(.6); shot('ls2')
f.click('accept',[732,651,104,42],wait=0); time.sleep(5); shot('ls3'); f.mark('done',[270,140,900,600]); f.done(1.5)
p.stdin.write('q'); p.stdin.flush(); p.wait(20)
