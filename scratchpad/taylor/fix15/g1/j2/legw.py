import numpy as np
res={}
for v,sole,cx in [('front',2401,800),('back',2406,830)]:
    m=np.load(v+'_mask.npy')
    L=[];R=[]
    for y in range(1150,sole+1):
        row=m[y]
        xs=np.flatnonzero(np.diff(np.r_[0,row.astype(int),0]))
        runs=[(xs[i],xs[i+1]) for i in range(0,len(xs),2) if xs[i+1]-xs[i]>20]
        # leg runs: runs whose centre within 400 px of cx; pick the one containing/closest left of cx and right of cx
        lr=[r for r in runs if (r[0]+r[1])/2<cx and (r[0]+r[1])/2>cx-330]
        rr=[r for r in runs if (r[0]+r[1])/2>cx and (r[0]+r[1])/2<cx+330]
        lw=max([r[1]-r[0] for r in lr]) if lr else 0
        rw=max([r[1]-r[0] for r in rr]) if rr else 0
        # if a single run spans cx (thighs joined)
        span=[r for r in runs if r[0]<cx<r[1]]
        L.append(lw);R.append(rw)
    res[v]=(np.array(L),np.array(R),sole)
import json
def feat(L,sole,y0=1150):
    h=sole-(np.arange(len(L))+y0)
    out={}
    # knee: local min of width in h 600-850
    sel=(h>600)&(h<850); i=np.argmin(np.where(sel,L,9999)); out['knee_min']=(int(h[i]),int(L[i]))
    sel=(h>300)&(h<600); i=np.argmax(np.where(sel,L,0)); out['calf_max']=(int(h[i]),int(L[i]))
    sel=(h>120)&(h<320); i=np.argmin(np.where(sel,L,9999)); out['ankle_min']=(int(h[i]),int(L[i]))
    for hh in [1000,900,800,700,600,500,400,300,250,200]:
        out['w@%d'%hh]=int(L[sole-hh-y0])
    return out
for v,(L,R,sole) in res.items():
    print(v,'imgL',feat(L,sole)); print(v,'imgR',feat(R,sole))
