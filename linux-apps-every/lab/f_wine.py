import sys; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
B=lambda x,y,w=74,h=22:[x-w/2,y-h/2,w,h]
move(760,600,.1); f=Film('windows-program'); time.sleep(.4)
f.click('exe',B(1053,240,60,60),n=2,wait=1.4); f.mark('fail',[419,313,602,169]); time.sleep(1.2)
f.click('choose',B(787,453,144,32),wait=1.2)
f.type('wine',[248,558,896,34],'wine',110,.4)
f.click('default',B(719,621,180,32),wait=.5); f.click('ok',B(1151,675,84,32),wait=0)
time.sleep(4.5); shot('w1'); f.click('lang',B(726,439),wait=1.5); shot('w2')
f.click('next1',B(831,549),wait=1.0); f.mark('n2',B(831,549),'click'); press(); time.sleep(.9); press(); time.sleep(.9); press(); time.sleep(.9); f.mark('install',B(831,549),'click'); press(); time.sleep(6); shot('w3')
f.mark('installed',[477,193,496,380]); f.click('finish',B(831,549),wait=6); shot('w4'); f.mark('runs',[0,0,1440,770]); f.done(1)
