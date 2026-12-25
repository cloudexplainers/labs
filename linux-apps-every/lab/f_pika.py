import sys; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
B=lambda x,y,w=120,h=42:[x-w/2,y-h/2,w,h]
P='never feed the launch gull'
move(1240,560,.1); f=Film('backup-setup'); time.sleep(.4)
f.click('setup',B(720,537,150),wait=.9); f.click('new',B(720,402,530),wait=.8); f.click('usb',B(720,496,530,54),wait=.8); f.click('continue',B(720,535),wait=.8)
f.click('encrypt',B(949,417,46,28),wait=.7); f.click('yes',B(720,415,250),wait=.7)
f.click('pw',B(600,400,250,30),wait=.15); typ(P,25); f.click('pw2',B(600,454,250,30),wait=.15); typ(P,25); time.sleep(.4)
f.click('create',B(720,574,108),wait=0); time.sleep(5); shot('p1'); f.done(1)
