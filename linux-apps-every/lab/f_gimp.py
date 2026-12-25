import sys; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
def heal(f=None):
    move(545,285); time.sleep(.3)
    subprocess.run(['xdotool','keydown','ctrl']); time.sleep(.25)
    if f: f.mark('source',[520,260,50,50],'click')
    press(); time.sleep(.2); subprocess.run(['xdotool','keyup','ctrl']); time.sleep(.6)
    move(598,214,.6); time.sleep(.2)
    if f: f.mark('gull',[590,195,85,50],'drag')
    button(1,1)
    for p in [(615,218),(630,224),(648,226),(664,228),(650,233),(632,232),(612,224)]: move(*p,.22)
    button(1,0)
    if f: f.ev[-1]['end']=f.t()
if sys.argv[1]=='try': heal(); time.sleep(2.5); shot('g5','100%')
else:
    f=Film('gimp-heal'); move(900,560,.1); time.sleep(.6)
    f.click('tool',[5,158,26,24],wait=.7); heal(f); time.sleep(1.8); move(560,480); f.mark('gone',[560,160,200,120]); time.sleep(1.6); f.mark('undo',[560,160,200,120]); key('ctrl+z'); time.sleep(1.4); f.mark('redo',[560,160,200,120]); key('ctrl+y'); f.done(1.8)
