import sys; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
B=lambda x,y,w=120,h=40:[x-w/2,y-h/2,w,h]
move(760,600,.1); f=Film('lost'); time.sleep(.5)
f.click('pick',B(557,378,100,110),wait=.7); f.mark('press',[447,321,546,154]); key('shift+Delete'); time.sleep(1.6); f.click('delete',B(938,446,84,34),wait=2.0); f.mark('gone',[491,320,629,120]); f.done(1.4); shot('l1')
key('alt+F4'); time.sleep(.5); sh('deja-dup',bg=True); time.sleep(3.5)
move(1240,660,.1); f=Film('restore'); time.sleep(.5)
f.click('browse',B(720,455,480,44),wait=2.0); f.click('day',B(720,242,400,54),wait=4.0); shot('r1')
f.click('folder',B(1053,250,100,100),wait=.4); f.mark('copy',B(1053,250,100,100)); key('ctrl+c'); time.sleep(.7)
f.click('home',B(388,238,120,26),wait=1.3); shot('r2'); f.mark('paste',[491,198,629,450]); key('ctrl+v'); t=time.time()
while time.time()-t<40:
    time.sleep(.5)
    if subprocess.run(['docker','exec','mint','sh','-c','[ $(ls "/home/you/Old PC" 2>/dev/null | wc -l) = 9 ] && [ $(stat -c %s "/home/you/Old PC/Launch video.mp4") = 1433446452 ] && ! pgrep -f nothing-xyz >/dev/null']).returncode==0: break
print('copied',round(time.time()-t,1)); time.sleep(2.5); shot('r3'); f.mark('back',[491,198,629,450]); f.done(1)
