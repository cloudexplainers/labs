import sys,math; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
def catmull(P,n=14):
    P=[P[0]]+P+[P[-1]]; o=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
        for i in range(n):
            t=i/n; o.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b,c,d)))
    return o+[P[-1]]
def ink(P,secs):
    pts=catmull(P); L=[0]
    for a,b in zip(pts,pts[1:]): L.append(L[-1]+math.dist(a,b))
    move(*P[0],.45); time.sleep(.08); button(1,1); t0=time.time()
    for p,l in zip(pts,L):
        xtest.fake_input(D,X.MotionNotify,x=round(p[0]*2),y=round(p[1]*2)); D.sync(); d=t0+secs*l/L[-1]-time.time()
        if d>0: time.sleep(d)
    button(1,0); time.sleep(.12)
# big looped capital, a run of small letters, a long tail; then an underline
S1=[(x,y+141) for x,y in [(652,424),(668,402),(690,383),(700,392),(684,420),(668,436),(662,428),(682,414),(706,404),(716,414),(708,428),(700,424),(710,410),(724,408),(728,424),(734,412),(744,408),(746,424),(752,410),(762,408),(764,424),(776,420),(786,394),(790,382),(782,392),(780,418),(790,426),(806,414),(824,418),(846,410),(868,414)]]
S2=[(x,y+141) for x,y in [(676,446),(740,441),(812,442),(858,436),(820,446)]]

f=None if sys.argv[1]=='try' else Film('sign'); move(960,680,.1); time.sleep(.5)
def field(i,x,line,t):
    move(x,line-18); time.sleep(.2); press(); time.sleep(.45)
    if f: f.type(i,[x-15,line-28,300 if x<900 else 105,30],t,60,.25)
    else: typ(t,60); time.sleep(.25)
def cl(i,b,w):
    if f: f.click(i,b,wait=w)
    else: move(b[0]+b[2]/2,b[1]+b[3]/2); press(); time.sleep(w)
cl('text',[323,110,22,22],.5)
field('name',655,252,'You'); field('car',655,298,'Blue van'); field('time',655,344,'5:30 am'); field('date',955,580,'April 1')
cl('pen',[9,110,22,22],.4)
if f: f.mark('sign',[637,519,250,74],'drag')
ink(S1,2.0); ink(S2,.5)
if f: f.ev[-1]['end']=f.t()
time.sleep(.9)
cl('export',[121,69,22,22],2.0)
shot('xo4')
if f:
    f.type('file',[230,40,1030,30],'Parking form signed',45,.4); key('Return'); f.mark('exported',[487,143,614,560]); f.done(2.2)
