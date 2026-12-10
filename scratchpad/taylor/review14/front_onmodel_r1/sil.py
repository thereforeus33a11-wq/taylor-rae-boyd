import numpy as np
from PIL import Image
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
def mask(f):
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    d=np.abs(a-np.array([201,201,201])).sum(2)
    return d>45, a
mc,a=mask(B+'fix14/front/clothed_v14a.png'); mb,b=mask(B+'fix14/front/bare_v14a.png')
# outer silhouette per row: leftmost and rightmost
for y in range(900,2420,20):
    xc=np.where(mc[y])[0]; xb=np.where(mb[y])[0]
    # list runs
    def runs(m):
        r=[];x=np.where(m)[0]
        if len(x)==0: return r
        s=x[0];p=x[0]
        for q in x[1:]:
            if q!=p+1: r.append((s,p)); s=q
            p=q
        r.append((s,p)); return [t for t in r if t[1]-t[0]>2]
    print(y,'C',runs(mc[y]),'B',runs(mb[y]))
