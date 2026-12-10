import numpy as np, sys
from PIL import Image
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
I='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/front/'
imgs={'af7':U+'af7a4a11-image.png','fc':I+'clothed_v14clean.png','fb':I+'bare_v14clean.png','2ce':U+'2ce65b02-image.png'}
def lum(a): return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
for k,p in imgs.items():
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    L=lum(a)
    ink=L<110
    # crown: per column, first ink pixel whose run of non-bg below is long
    R,G,B=a[...,0],a[...,1],a[...,2]
    if k in('af7','2ce'):
        bg=(B>R+25)&(B>G-5)   # sky
    else:
        bg=(np.abs(R-G)<8)&(np.abs(G-B)<8)&(R>185)&(R<215)
    best=None
    for x in range(680,930):
        col=~bg[:300,x]
        y=0
        while y<300:
            if col[y]:
                y2=y
                while y2<300 and col[y2]: y2+=1
                if y2-y>40:
                    if best is None or y<best[0]: best=(y,x)
                    break
                y=y2
            else: y+=1
    # also first ink in that column
    cy,cx=best
    iy=cy
    while not ink[iy,cx] and iy<cy+10: iy+=1
    # iris: teal
    teal=(G>150)&(B>140)&(R<120)&(G-R>70)
    res={}
    for side,(x0,x1) in {'imgL':(680,800),'imgR':(800,930)}.items():
        m=teal[200:330,x0:x1]
        ys,xs=np.nonzero(m)
        res[side]=(xs.mean()+x0, ys.mean()+200, len(xs))
    # sole: lowest non-bg pixel in feet zone
    nb=~bg
    rows=np.nonzero(nb[2000:,500:1200].any(1))[0]
    sole=2000+rows.max()
    # per foot
    feet={}
    for nm,(x0,x1) in {'imgL':(500,800),'imgR':(850,1200)}.items():
        r=np.nonzero(nb[2000:,x0:x1].any(1))[0]; feet[nm]=2000+r.max()
    print(k,'crown nonbg',best,'ink',iy,'iris',{s:(round(v[0],1),round(v[1],1),v[2]) for s,v in res.items()},'sole',sole,feet)
