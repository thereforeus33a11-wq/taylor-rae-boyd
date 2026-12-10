"""herright: one procedural freckle field (spec 8), rendered as a log-ratio map shared by clothed and bare."""
import sys; sys.path.insert(0,'tools')
from lib import *
import os; rng=np.random.default_rng(int(os.environ.get("SEED","7")))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
B=load('w/B0b.png'); Lb=lum(B)
arm=np.array(Image.open('m/arm.png'))>127
hand=np.load('w/hand_D.npy')
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# back outline of the buttock = leftmost dark pixel per row (bare)
xb=np.full(H,np.nan)
for y in range(985,1300):
    xs=np.nonzero(Lb[y,600:760]<90)[0]
    if len(xs): xb[y]=600+xs[0]
ys=np.arange(985,1300); ok=~np.isnan(xb[ys]); co=np.polyfit(ys[ok],xb[ys][ok],6); xbf=np.polyval(co,np.arange(H))
print('back contour',[(y,round(float(xbf[y]),1)) for y in (1000,1050,1100,1150,1200,1250,1290)])
inside=(yy>=960)&(yy<=1310)&(xx>=xbf[:,None]+3)
er=np.sqrt(((xx-742)/122.)**2+((yy-1150)/168.)**2)
ell_w=1-sm(0.82,1.0,er)                # soft elliptical extent of the buttock field (not tied to any tan line)
# ---- density (dots / px^2) ----
cx,cy=706.,1214.
sy=np.where(yy<cy,82.,50.)
peak=0.0029*np.exp(-0.5*((xx-cx)/58.)**2-0.5*((yy-cy)/sy)**2)
floor=0.0008*ell_w
front=1-sm(830,875,xx)               # thins toward the side of the hip
fold=1-sm(1262,1294,yy)              # stops before the gluteal fold / back of the thigh
cleft=0.55+0.45*sm(0,22,xx-xbf[:,None])   # slightly thinner right at the back contour (toward the cleft)
dens_butt=(peak*ell_w+floor)*front*fold*cleft*inside
# shoulders: light dusting on the top/back of the shoulder cap and the back of the upper arm below it
sh=poly([(712,470),(745,452),(790,448),(822,458),(838,478),(836,512),(800,520),(760,525),(725,530),(708,515)])
ua=poly([(708,578),(745,578),(745,640),(730,662),(710,650)])
dens_sh=0.0011*sh+0.0014*ua*(1-sm(615,665,yy))
# ---- clumped Poisson placement (buttock field and shoulder dusting placed separately) ----
pts=[]
def far_enough(x,y,r):
    for (px,py,pr,_) in pts:
        if (px-x)**2+(py-y)**2 < (pr+r+2.2)**2: return False
    return True
def place(dens_, rng_, shoulder_field, clump=0.55):
    tot=dens_.sum(); flat=dens_.ravel()/tot
    n_par=rng_.poisson(tot*0.62)
    parents=rng_.choice(flat.size,size=n_par,p=flat)
    cands=[]
    for p in parents:
        py,px=divmod(p,W); px+=rng_.random(); py+=rng_.random()
        k=min(1+rng_.geometric(clump)-1,4)
        cands.append((px,py))
        for j in range(k-1):
            a=rng_.random()*2*np.pi; d=3.8+abs(rng_.normal(0,2.5))
            cands.append((px+d*np.cos(a),py+d*np.sin(a)))
    rng_.shuffle(cands)
    for (x,y) in cands:
        if not (0<=x<W and 0<=y<H) or dens_[int(y),int(x)]<=0: continue
        local=dens_[int(y),int(x)]
        if shoulder_field:
            d=float(np.clip(np.exp(rng_.normal(np.log(1.2),0.25)),0.9,1.8))
        else:
            d=float(np.clip(np.exp(rng_.normal(np.log(1.35+45*local),0.36)),0.95,3.5))
        if far_enough(x,y,d/2): pts.append((x,y,d/2,shoulder_field))
    return tot
mask_ok=(~cv2.dilate(hand.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool))*(~(arm&(yy>700)))
db=dens_butt*mask_ok; dsh=dens_sh*1.0*mask_ok
print('expected dots butt',round(float(db.sum()),1),'shoulder',round(float(dsh.sum()),1))
place(db,rng,False)
place(dsh,np.random.default_rng(int(os.environ.get("SH_SEED","31"))),True,clump=0.7)
dens=db+dsh
def cnt(x0,y0,x1,y1): return sum(1 for p in pts if x0<=p[0]<x1 and y0<=p[1]<y1)
best=max(((cnt(x,y,x+50,y+50),x,y) for x in range(640,860,5) for y in range(1000,1300,5)))
print('densest 50x50',best,'placed',len(pts),'butt',sum(1 for p in pts if not p[3]),'shoulder/arm',sum(1 for p in pts if p[3]))
print('visible back strip (x<705, not hand):',sum(1 for p in pts if p[0]<705 and not p[3]))
REF=np.array([243,207,178],np.float32)
def hexc(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)
dark0,dark1=hexc('#5E4438'),hexc('#73513F'); typ=hexc('#8F6655'); f0,f1=hexc('#876A59'),hexc('#9D7865')
LR=np.zeros((H,W,3),np.float32); A=np.zeros((H,W),np.float32)
ss=6
for (x,y,r,shoulder) in pts:
    d=2*r
    if d>=2.0: col=dark0+(dark1-dark0)*rng.random(); a=rng.uniform(0.85,1.0)
    elif d>=1.4: col=typ+(dark1-typ)*rng.random(); a=rng.uniform(0.75,0.95)
    else: col=f0+(f1-f0)*rng.random(); a=rng.uniform(0.6,0.85)
    if shoulder: a*=0.62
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
    m=cv2.GaussianBlur(m,(0,0),0.33)*a
    LR[y0:y0+n,x0:x0+n]+=m[...,None]*np.log(col/REF)[None,None,:]
    A[y0:y0+n,x0:x0+n]=np.maximum(A[y0:y0+n,x0:x0+n],m)
np.save('w/frk_LR.npy',LR.astype(np.float16)); np.save('w/frk_A.npy',A.astype(np.float16))
np.save('w/frk_pts.npy',np.array(pts,np.float32))
vis=B.copy(); m=dens>0; vis[m]=vis[m]*0.7+np.array([0,255,0])*0.3*np.clip(dens[m]/0.0042,0,1)[:,None]
for (x,y,r,s) in pts: cv2.circle(vis,(int(x),int(y)),max(1,int(r+0.5)),(255,0,0),-1)
save(vis[420:1330,600:950],'v/frk_density.png')
