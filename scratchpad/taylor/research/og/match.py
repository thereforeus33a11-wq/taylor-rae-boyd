import glob, numpy as np, cv2
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def load(n):
    im=cv2.imread(glob.glob(U+n+'*')[0],cv2.IMREAD_COLOR)
    return cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
pages={'p1':load('9a2d88df'),'p2':load('33a7fbe2'),'p3':load('f0e82b9e')}
# work at p2-native scale: downscale p1,p3 by 828/2459
ds=828/2459
P={k:(cv2.resize(v,None,fx=ds,fy=ds,interpolation=cv2.INTER_AREA) if k!='p2' else v) for k,v in pages.items()}
for c in ['12798f63','e588cf40','7570699c','3401617f','dbcb6747','eb06e4b5','682ff3a1','c59e6b45','6df88b20','e0ecdde0']:
    t0=load(c)
    best=None
    for k,pg in P.items():
        for s in np.arange(0.2,1.3,0.01):
            t=cv2.resize(t0,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
            if t.shape[0]>pg.shape[0] or t.shape[1]>pg.shape[1] or t.shape[0]<40: continue
            r=cv2.matchTemplate(pg,t,cv2.TM_CCOEFF_NORMED)
            _,mx,_,loc=cv2.minMaxLoc(r)
            if best is None or mx>best[0]: best=(mx,k,s,loc,t.shape)
    mx,k,s,loc,sh=best
    # refine
    for s2 in np.arange(s-0.01,s+0.01,0.001):
        t=cv2.resize(t0,None,fx=s2,fy=s2,interpolation=cv2.INTER_AREA)
        if t.shape[0]>P[k].shape[0] or t.shape[1]>P[k].shape[1]: continue
        r=cv2.matchTemplate(P[k],t,cv2.TM_CCOEFF_NORMED); _,m2,_,l2=cv2.minMaxLoc(r)
        if m2>mx: mx,s,loc=m2,s2,l2
    if k!='p2':
        # express in full-res page coords
        f=1/ds; print(f"{c}: page {k} score {mx:.3f}  closeup px -> page px factor {s*f:.3f}; origin in page ({loc[0]*f:.0f},{loc[1]*f:.0f}); native(828) factor {s:.3f}")
    else:
        print(f"{c}: page {k} score {mx:.3f}  closeup px -> page px factor {s:.3f}; origin ({loc[0]},{loc[1]})")
