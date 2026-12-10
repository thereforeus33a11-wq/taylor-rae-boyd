# t04e (bare): AA for the two sleeve tan lines (pale above / tan below), adaptive two-colour edge per column
import sys; sys.path.insert(0,sys.path[0])
from geo import *
from edgefix import *
D=sys.path[0]+'/..'
B=L(D+'/stages2/B_t04d.png'); C=L(D+'/stages2/C_t04d.png')
o=B.copy()
for box,g in (((606,664,596,644),lambda x: 606+(x-606)*0.42),((1020,1062,594,636),lambda x: 628-(x-1020)*0.55)):
    p=measure_adaptive(B,box,'col',guess=g,halfwin=7)
    ok=~np.isnan(p); print(box,'missing',int((~ok).sum()))
    ps=smooth(p,med=3,win=9,poly=2)
    p=np.where(ok,p,ps)
    dev=np.abs(p-ps); print('max dev %.2f'%dev.max())
    x0=box[0]
    A=lambda t,q,p=p,ps=ps,x0=x0: B[int(np.floor(min(p[t-x0],ps[t-x0])))-3,t]
    Bc=lambda t,q,p=p,ps=ps,x0=x0: B[int(np.ceil(max(p[t-x0],ps[t-x0])))+3,t]
    o=apply(o,box,ps,A,Bc,'col',+1,span=(2,2))
S(o,D+'/stages2/B_t04e.png'); S(C,D+'/stages2/C_t04e.png')
