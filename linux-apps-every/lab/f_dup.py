import sys; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
B=lambda x,y,w=120,h=40:[x-w/2,y-h/2,w,h]
P='never feed the launch gull'
move(1240,660,.1); f=Film('backup'); time.sleep(.4)
f.click('first',B(720,459,280),wait=1.1); f.click('where',B(880,301,140,30),wait=1.0); f.mark('places',[836,321,182,182]); time.sleep(.6)
f.click('local',B(920,480,150,30),wait=.7); f.click('folder',B(918,356,32,32),wait=1.3); f.click('usb',B(235,307,130,26),wait=.7); f.click('select',B(1218,747,84,32),wait=1.0)
f.click('backup',B(916,198,84,34),wait=1.6); f.click('pw',B(660,378,200,30),wait=.15); typ(P,25); f.click('pw2',B(660,433,200,30),wait=.15); typ(P,25); f.click('remember',B(844,487,46,26),wait=.4)
f.click('go',B(802,549,156,42),wait=1); t=time.time(); time.sleep(2); quiet=0
run=lambda: subprocess.run(['docker','exec','mint','pgrep','-x','restic'],capture_output=True).returncode==0
while time.time()-t<60 and quiet<3: time.sleep(.4); quiet=0 if run() else quiet+1
print('ran',round(time.time()-t,1)); time.sleep(.6); f.mark('done',[480,315,480,55]); shot('d1'); f.done(1.5)
