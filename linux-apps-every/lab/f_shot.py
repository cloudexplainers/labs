import sys; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
def drag(a,b,s): move(*a); time.sleep(.15); button(1,1); time.sleep(.08); move(*b,s); time.sleep(.1); button(1,0)
def wheel(n):
    for _ in range(n): button(4,1); button(4,0); time.sleep(.04)
B=lambda x,y=744:[x-16,y-16,32,32]
move(1250,560,.1); f=Film('screenshot'); time.sleep(.4)
sh('flatpak run org.flameshot.Flameshot gui',bg=True); time.sleep(2.2)
f.drag('area',(292,150),(1148,722),1.0,.7); shot('s1')
f.click('arrow',B(461),wait=.3); move(700,330,.4); wheel(8); f.drag('point',(912,268),(950,372),.7,.4)
f.click('text',B(646),wait=.3); move(806,205,.4); wheel(13); time.sleep(.2); press(); time.sleep(.4); f.type('words',[790,185,330,70],"I'm up here!",60,.4); move(520,430,.4); press(); time.sleep(.4); shot('s2')
f.click('blur',B(720),wait=.3); wheel(4); f.drag('hide',(520,682),(980,721),.9,.7); shot('s3')
f.click('copy',B(905),wait=1.6); f.mark('copied',[940,5,480,90]); f.done(1.2)
