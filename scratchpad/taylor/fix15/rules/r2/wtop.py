import sys, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/rules')
from measure_v14 import ld, FILES, denim
from probe import classes, crown_sole
for v,xs,y0,y1 in [('back',range(590,1071,10),900,1120),('front',range(570,1031,10),960,1120)]:
    c,b=(ld(p) for p in FILES[v]); dm=denim(c)
    _,sole=crown_sole(classes(b)[3])
    # silhouette: foreground of bare
    out=[]
    for x in xs:
        col=dm[y0:y1,x]; ys=np.where(col)[0]
        # first run of >=4 denim px
        top=None
        for i in range(len(col)-4):
            if col[i:i+4].all(): top=y0+i; break
        out.append(f'{x}:{top}(h{sole-top if top else None})')
    print(v,'sole',sole); print('  '+' '.join(out))
