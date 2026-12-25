import sys; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
X0=lambda s:348+834*s/240.74
move(760,740,.1); f=Film('trim'); time.sleep(.6)
f.drag('start',(X0(80.3),643),(X0(57),643),1.5,1.2)
f.drag('end',(X0(160.5),643),(X0(112),643),1.5,1.4)
f.click('trim',[246,31,62,34],wait=1.6)
f.type('name',[230,40,1030,30],'Liftoff',55,.4)
f.click('save',[1185,733,66,28],wait=0)
time.sleep(6); f.mark('saved',[680,545,480,40]); f.done(1.5)
