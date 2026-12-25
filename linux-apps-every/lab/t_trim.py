import sys; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
# timeline: x 348..1182 = 0..240.74 s
X0=lambda s:348+834*s/240.74
move(X0(80.3),643); time.sleep(.3); button(1,1); move(X0(57),643,1.2); time.sleep(.2); button(1,0); time.sleep(3); shot('vt2')
move(X0(160.5),643); time.sleep(.3); button(1,1); move(X0(110),643,1.2); time.sleep(.2); button(1,0); time.sleep(3); shot('vt3')
