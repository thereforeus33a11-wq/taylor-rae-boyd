from PIL import Image
import numpy as np, cv2, sys
def mask(f):
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=a[5,5]; d=np.abs(a-bg).sum(2); m=(d>30).astype(np.uint8)
    # fill holes
    n,lab,st,c=cv2.connectedComponentsWithStats(1-m,4)
    for i in range(1,n):
        x,y,w,h,ar=st[i]
        if x>0 and y>0 and x+w<m.shape[1] and y+h<m.shape[0] and ar<20000: m[lab==i]=1
    return m,a
mf,af=mask(sys.argv[1]); mb,ab=mask(sys.argv[2])
mb=mb[:,::-1]; ab=ab[:,::-1]
def ext(m):
    r=np.where(m.any(1))[0]; return r.min(),r.max()
# use sole rows and ahoge-independent: use row of feet bottom; scale by crown-sole
tf,bf=ext(mf); tb,bb=ext(mb)
print('front',tf,bf,'back',tb,bb)
s=(bf-tf)/(bb-tb)
H=int(round(mb.shape[0]*s)); W=int(round(mb.shape[1]*s))
mb2=cv2.resize(mb,(W,H),interpolation=cv2.INTER_NEAREST)
ab2=cv2.resize(ab.astype(np.uint8),(W,H))
dy=bf-int(round(bb*s))
# x align by centroid of rows 1500-2400
def cx(m,y0,y1):
    ys,xs=np.where(m[y0:y1]); return xs.mean()
dx=int(round(cx(mf,1450,2350)-cx(mb2,1450-dy,2350-dy)))
print('scale',s,'dy',dy,'dx',dx)
canvas=np.zeros_like(mf)
Hc,Wc=mf.shape
out=np.full((Hc,Wc,3),255,np.uint8)
mbp=np.zeros_like(mf)
for y in range(Hc):
    yy=y-dy
    if 0<=yy<H:
        row=mb2[yy]
        xs=np.arange(Wc)-dx
        ok=(xs>=0)&(xs<W)
        mbp[y,ok]=row[xs[ok]]
out[(mf==1)&(mbp==0)]=(220,60,60)
out[(mf==0)&(mbp==1)]=(60,60,220)
out[(mf==1)&(mbp==1)]=(190,190,190)
Image.fromarray(out).save(sys.argv[3])
