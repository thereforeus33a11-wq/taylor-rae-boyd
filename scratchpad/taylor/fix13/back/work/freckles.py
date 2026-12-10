"""One procedural freckle field for the back view (spec 8). Shared by clothed and bare."""
from common import *
rng=np.random.default_rng(20261204)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
B=load('body_T.png'); Lb=B.mean(2)
fig=~bgmask(B)
CLEFT=832.0
# gluteal fold y per x (measured from Q lines): approx curve, left and right
def fold_y(x):
    # lower boundary of each cheek: ~1250 near cleft, rising to ~1215 at outer side
    d=np.abs(x-CLEFT)
    return 1252-0.0009*(d-20).clip(0)**2
FY=fold_y(xx)
dens=np.zeros((H,W),np.float32)
for cx,sgn in [(690.,-1),(974.,1)]:
    cy=1172.
    sy=np.where(yy<cy,78.,34.)
    peak=0.0021*np.exp(-0.5*((xx-cx)/58.)**2-0.5*((yy-cy)/sy)**2)
    dens+=peak
# whole-cheek floor
cheek=(np.abs(xx-CLEFT)<255)&(yy>985)
floor=0.0007*cheek*sm(985,1025,yy)
dens+=floor
# thin toward the cleft
dens*=0.25+0.75*sm(6,38,np.abs(xx-CLEFT))
# stop before the gluteal fold (fade over the last ~30 px)
dens*=1-sm(FY-34,FY-8,yy)
# only inside the body, away from the silhouette and ink
inkm=(Lb<100)
dink=cv2.distanceTransform((~inkm).astype(np.uint8),cv2.DIST_L2,5)
dbg=cv2.distanceTransform(fig.astype(np.uint8),cv2.DIST_L2,5)
dens*=(dink>3.0)*(dbg>11)
butt=dens.copy()
# shoulders + backs of upper arms (sparse dusting)
shL=poly([(600,470),(640,452),(690,452),(705,470),(690,560),(660,600),(625,640),(600,640),(590,560)])
shR=poly([(985,455),(1030,455),(1065,480),(1080,560),(1085,640),(1060,650),(1030,630),(1005,590),(990,520)])
dsh=0.0009*(shL|shR)*(dink>3)*(dbg>8)
dens=butt+dsh
area=float(dens.sum()); print('expected dots',round(area,1),'butt',round(float(butt.sum()),1),'sh',round(float(dsh.sum()),1))
flat=dens.ravel()/dens.sum()
npar=rng.poisson(area*0.55)
par=rng.choice(flat.size,size=npar,p=flat)
cands=[]
for p in par:
    py,px=divmod(int(p),W); px+=rng.random(); py+=rng.random()
    k=min(1+rng.geometric(0.5)-1,4)
    cands.append((px,py))
    for j in range(k-1):
        a=rng.random()*2*np.pi; d=4.0+abs(rng.normal(0,2.8))
        cands.append((px+d*np.cos(a),py+d*np.sin(a)))
rng.shuffle(cands)
pts=[]
def ok(x,y,r):
    for (px,py,pr,_) in pts:
        if (px-x)**2+(py-y)**2<(pr+r+2.2)**2: return False
    return True
for (x,y) in cands:
    if not(0<=x<W and 0<=y<H): continue
    loc=dens[int(y),int(x)]
    if loc<=0: continue
    sh= y<700
    d=float(np.clip(np.exp(rng.normal(np.log(1.3+120*min(loc,0.0034)*(not sh)),0.38)),1.25,3.5))
    if sh: d=min(d,2.0)
    if ok(x,y,d/2): pts.append((x,y,d/2,sh))
# spec 8: about 6-10 dots per 50x50 px in the densest area -> trim the few over-dense clumps (drop their smallest dots)
def wcount(x0,y0): return [i for i,p in enumerate(pts) if x0<=p[0]<x0+50 and y0<=p[1]<y0+50 and not p[3]]
while True:
    c,x0,y0=max((len(wcount(x,y)),x,y) for x in range(560,1110,5) for y in range(940,1300,5))
    if c<=10: break
    ids=wcount(x0,y0); j=min(ids,key=lambda i: pts[i][2]); pts.pop(j)
print('placed',len(pts),'butt',sum(1 for p in pts if not p[3]),'shoulder',sum(1 for p in pts if p[3]))
def cnt(x0,y0): return sum(1 for p in pts if x0<=p[0]<x0+50 and y0<=p[1]<y0+50)
best=max((cnt(x,y),x,y) for x in range(600,1060,5) for y in range(1000,1260,5)); print('densest 50x50',best)
REF=np.array([243,205,182],np.float32)
def hx(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)
d0,d1=hx('#5E4438'),hx('#73513F'); ty=hx('#8F6655'); f0,f1=hx('#876A59'),hx('#9D7865')
LR=np.zeros((H,W,3),np.float32); AM=np.zeros((H,W),np.float32)
ss=6
for (x,y,r,sh) in pts:
    d=2*r
    if d>=2.0: col=d0+(d1-d0)*rng.random(); a=rng.uniform(0.85,1.0)
    elif d>=1.4: col=ty+(d1-ty)*rng.random(); a=rng.uniform(0.75,0.95)
    else: col=f0+(f1-f0)*rng.random(); a=rng.uniform(0.6,0.85)
    if sh: a*=0.6
    asp=rng.uniform(1.0,1.35); ang=rng.uniform(0,np.pi)
    R=int(np.ceil(r*asp+2)); x0=int(np.floor(x))-R; y0=int(np.floor(y))-R; n=2*R+1
    im=Image.new('L',(n*ss,n*ss),0); dr=ImageDraw.Draw(im)
    def ell(cx_,cy_,rx,ry,th):
        t=np.linspace(0,2*np.pi,24); X=cx_+rx*np.cos(t)*np.cos(th)-ry*np.sin(t)*np.sin(th); Y=cy_+rx*np.cos(t)*np.sin(th)+ry*np.sin(t)*np.cos(th)
        dr.polygon([((X[i]-x0)*ss,(Y[i]-y0)*ss) for i in range(24)],fill=255)
    ell(x,y,r*asp,r/asp,ang)
    if d>1.6 and rng.random()<0.45:
        a2=rng.uniform(0,2*np.pi); ell(x+0.45*r*np.cos(a2),y+0.45*r*np.sin(a2),r*0.6,r*0.5,ang+1)
    m=np.array(im.resize((n,n),Image.BOX)).astype(np.float32)/255.
    m=cv2.GaussianBlur(m,(0,0),0.42)*a
    ys_=slice(y0,y0+n); xs_=slice(x0,x0+n)
    LR[ys_,xs_]=np.minimum(LR[ys_,xs_],m[...,None]*np.log(col/REF)[None,None,:])
    AM[ys_,xs_]=np.maximum(AM[ys_,xs_],m)
np.save('frk_LR.npy',LR.astype(np.float16)); np.save('frk_pts.npy',np.array(pts,np.float32))
vis=B.copy(); vis[...,1]=np.clip(vis[...,1]+dens/0.0034*120,0,255); save(vis[850:1320,540:1120],'frk_density.png')
