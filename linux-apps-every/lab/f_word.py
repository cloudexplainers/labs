import sys; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
B=lambda x,y,w=100,h=110:[x-w/2,y-h/2,w,h]
n=sys.argv[1]
move(1000,560,.1); f=Film('word-'+n); time.sleep(.2); f.click('open',B(805,250),n=2,wait=3.4)
move(318,118); f.mark('font',[246,102,176,34]); time.sleep(1.8)
move(70,760); f.mark('pages',[20,748,110,22]); time.sleep(1.5)
f.click('view',B(1200,760,26,20),wait=1.0)
for i in range(4): f.click('out%d'%i,B(1263,760,20,20),wait=.25)
time.sleep(1.8); shot('w-'+n); f.done(1.5)
