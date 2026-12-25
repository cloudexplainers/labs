import sys; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
B=lambda x,y,w=120,h=42:[x-w/2,y-h/2,w,h]
move(1240,560,.1); f=Film('backup-run'); time.sleep(.4)
f.click('run',B(720,277,210),wait=1.2); f.click('pass',B(700,412,220,30),wait=.2); typ('never feed the launch gull',25); f.click('go',B(803,472,150),wait=2); t=time.time(); prev=0; shot('p2')
use=lambda: int(subprocess.run(['docker','exec','mint','sh','-c','pgrep -fc [b]org.*create; true'],capture_output=True,text=True).stdout or 0)
while time.time()-t<50 and use(): time.sleep(.5)
print('borg ended after',round(time.time()-t+1,1)); time.sleep(1); shot('p3'); f.mark('done',[437,177,566,55]); f.click('archives',B(720,75,96,34),wait=1.5); shot('p4'); f.done(1)
