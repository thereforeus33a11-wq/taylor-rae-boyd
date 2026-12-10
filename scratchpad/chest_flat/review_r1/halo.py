import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
def load(p): return np.asarray(Image.open(p).convert('L')).astype(float)
def edge(L,y,xr,side):
    seg=L[y,xr[0]:xr[1]]
    fg=seg<120
    xs=np.nonzero(fg)[0]
    return xr[0]+(xs.min() if side=='L' else xs.max())
for v,side,xr,ys in [('hisleft','L',(560,900),range(610,830,15)),('hisright','R',(800,1100),range(580,810,15))]:
    for tag,p in [('orig',f'{S}/venice_help/turnaround/final/clothed_{v}.png'),('new',f'{S}/chest_flat/final/clothed_{v}.png')]:
        L=load(p); rows=[]
        for y in ys:
            e=edge(L,y,xr,side)
            sgn=-1 if side=='L' else 1
            prof=[L[y,e+sgn*d] for d in range(0,14)]
            far=np.mean([L[y,e+sgn*d] for d in range(40,60)])
            rows.append(np.array(prof)-far)
        m=np.mean(rows,0)
        print(v,tag,'bg-relative lum at dist 0..13 outside edge:',' '.join(f'{x:+.0f}' for x in m))
