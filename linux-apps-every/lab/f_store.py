import sys; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
c=lambda x,y,w,h:[x*1.2-w*.6,y*1.2-h*.6,w*1.2,h*1.2]   # measured on a 1200 px still
move(700,560,.1); shot('s0'); f=Film('store'); time.sleep(.6)
f.click('search',c(380,38,120,26),wait=.3); f.type('gimp',c(380,38,150,26),'gimp',90,2.2); f.click('app',c(381,111,206,82),wait=2.6)
f.mark('small',c(424,529,286,18)); time.sleep(1.6)
f.click('menu',c(852,112,150,28),wait=.9); f.click('flatpak',c(842,138,140,24),wait=3.2); move(760,560); shot('s1'); f.mark('big',c(416,529,266,18)); time.sleep(2.2)
f.click('menu2',c(852,112,150,28),wait=.9); f.click('system',c(842,88,140,24),wait=2.4); shot('s2')
f.click('install',c(852,77,150,28),wait=3); f.click('continue',c(759,492,72,28),wait=3); shot('s3'); time.sleep(14); shot('s4'); f.done(1)
