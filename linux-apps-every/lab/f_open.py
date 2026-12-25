import sys; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
B=lambda x,y,w=100,h=110:[x-w/2,y-h/2,w,h]
P=dict(csv=(557,250),heic=(682,248),docx=(805,250),mp4=(930,255),exe=(1053,250),pdf=(557,372),psd=(682,378),xlsx=(805,374))
W=dict(csv=5,heic=2,docx=3,mp4=11,pdf=2.2,xlsx=3)
for n in sys.argv[1:]:
    move(1000,560,.1); f=Film('open-'+n); time.sleep(.2); f.click(n,B(*P[n]),n=2,wait=W.get(n,2)); shot('o-'+n); f.done(.5)
    if n not in('psd','exe'): key('alt+F4'); time.sleep(1.2)
    else: key('Escape'); time.sleep(.8)
