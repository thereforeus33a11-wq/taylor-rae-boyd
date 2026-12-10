import numpy as np
from PIL import Image
from scipy import ndimage as nd
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
P={'base':S+'/fly_closed/final/clothed_front.png','A':S+'/v3/level/A/front.png','B':S+'/v3/level/B/front.png'}
for k,p in P.items():
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    R,G,B=a[...,0],a[...,1],a[...,2]; L=0.299*R+0.587*G+0.114*B
    yy,xx=np.mgrid[0:L.shape[0],0:L.shape[1]]
    d=(L<50)&(yy>460)&(yy<482)&(xx>812)&(xx<875)
    lb,n=nd.label(d); out=[]
    for j in range(1,n+1):
        m=lb==j
        if m.sum()>8: out.append((round(xx[m].mean(),1),round(yy[m].mean(),1),int(m.sum())))
    # chin tip: lowest row with skin-ish between face lines above choker; find the jaw V outline: dark line pixels L<90 in y 485-510 x 820-880
    ln=(L<90)&(yy>480)&(yy<512)&(xx>815)&(xx<885)
    ys=yy[ln]; 
    # choker top per column x 830-866
    ch=[]
    for x in range(810,890,4):
        col=L[480:540,x]; idx=np.nonzero(col<25)[0]
        ch.append((x,480+idx[0] if len(idx) else -1))
    print(k,'bites',out)
    print('  choker top',ch)
    # sclera per eye in rows iris_cy-3..+3
    for (cx,cy) in ([(775,382),(899,368)] if k=='base' else [(787,375),(912,374)] if k=='A' else [(785,375),(910,374)]):
        res=[]
        for y in range(cy-2,cy+5):
            row=L[y,cx-70:cx+70]; w=(row>200)&(np.abs(R[y,cx-70:cx+70]-B[y,cx-70:cx+70])<25)
            xs=np.nonzero(w)[0]+cx-70
            if len(xs): res.append((xs.min(),xs.max()))
        lo=np.median([r[0] for r in res]); hi=np.median([r[1] for r in res])
        print('  eye at',cx,cy,'sclera %.0f-%.0f mid %.1f'%(lo,hi,(lo+hi)/2))
