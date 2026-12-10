import sys; sys.path.insert(0,'.')
from mask import *
S=sys.argv[1]; kind=sys.argv[2]
def runs(row):
    r=[];inr=False
    for x,v in enumerate(row):
        if v and not inr: s=x; inr=True
        if not v and inr: r.append((s,x-1)); inr=False
    if inr: r.append((s,len(row)-1))
    return r
for v,mir in [('front',False),('back',True)]:
    a=load(f'{S}/fix14/{v}/{kind}_v14.png'); m=figmask(a)
    if mir: m=m[:,::-1]
    mb=figmask(load(f'{S}/fix14/{v}/bare_v14.png'))
    w=m.sum(1); crown=int(np.where(w>100)[0][0]); sole=int(np.where(mb.any(1))[0][-1]); H=sole-crown
    # crotch x: in rows ~ 50-52% find the gap between legs
    print('==',v,'crown',crown,'sole',sole,'H',H)
    for pct in range(14,58,1):
        y=int(crown+pct/100*H)
        rr=[(round(s,0),round(e,0)) for s,e in runs(m[y])]
        print(pct,y,rr)
