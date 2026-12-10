"""One procedural freckle field (spec 8), rendered as a per-pixel log-ratio map shared by the clothed and bare images."""
import sys; sys.path.insert(0,'tools')
from lib import *
rng=np.random.default_rng(20261204)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
Kb=load('w/Kb_tan.png'); Lb=lum(Kb)
arm=np.array(Image.open('m/arm.png'))>127
# ---------- body masks ----------
# back outline of the buttock (rightmost dark pixel per row, measured on the bare base)
xb=np.full(H,np.nan)
for y in range(990,1305):
    xs=np.nonzero(Lb[y,900:1045]<90)[0]
    if len(xs): xb[y]=900+xs[-1]
ys=np.arange(990,1305); ok=~np.isnan(xb[ys]); co=np.polyfit(ys[ok],xb[ys][ok],6); xbf=np.polyval(co,np.arange(H))
inside_butt=(yy>=995)&(yy<=1300)&(xx<=xbf[:,None]-1)&(xx>=870)
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------- density (dots per px^2) ----------
cx,cy=982.,1163.
sy=np.where(yy<cy,62.,36.)
peak=0.0038*np.exp(-0.5*((xx-cx)/42.)**2-0.5*((yy-cy)/sy)**2)
floor=0.0006*sm(1000,1040,yy)*(1-sm(1215,1262,yy))
# thin toward the front of the buttock (toward the hip) and toward the cleft side is outside the profile
floor*=sm(880,930,xx)
fold=1-sm(1238,1282,yy)          # stops before the gluteal fold / back of thigh
dens_butt=(peak+floor)*fold*inside_butt
# shoulders (tops and backs) + back of the upper arm just below the shoulder: light, sparse dusting
sh_reg=poly([(805,488),(840,466),(880,458),(920,462),(944,486),(950,530),(946,560),(905,548),(862,544),(830,520),(808,505)])
dens_sh=0.0008*sh_reg
ua_reg=poly([(905,580),(940,578),(946,600),(944,650),(930,655),(912,640),(900,610)])
dens_ua=0.0013*ua_reg*(1-sm(600,655,yy))
dens=dens_butt+dens_sh+dens_ua
dens*=~cv2.dilate(arm.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)|(yy<700)
# ---------- clumped inhomogeneous Poisson placement ----------
pts=[]
def far_enough(x,y,r):
    for (px,py,pr,_) in pts:
        if (px-x)**2+(py-y)**2 < (1.0*(pr+r)+2.0)**2: return False
    return True
area_density=dens.sum(); print('expected dots', round(float(area_density),1))
flat=dens.ravel()/dens.sum()
n_par=rng.poisson(area_density*0.62)
parents=rng.choice(flat.size,size=n_par,p=flat)
cands=[]
for p in parents:
    py,px=divmod(p,W); px+=rng.random(); py+=rng.random()
    k=1+rng.geometric(0.55)-1  # 1..: mostly 1-2, sometimes 3-4
    k=min(k,4)
    cands.append((px,py))
    for j in range(k-1):
        a=rng.random()*2*np.pi; d=3.8+abs(rng.normal(0,2.5))
        cands.append((px+d*np.cos(a),py+d*np.sin(a)))
rng.shuffle(cands)
region='butt'
for (x,y) in cands:
    if not (0<=x<W and 0<=y<H) or dens[int(y),int(x)]<=0: continue
    local=dens[int(y),int(x)]
    shoulder = y<700
    # size: lognormal around 1.5 px, slightly larger where dense
    d=float(np.clip(np.exp(rng.normal(np.log(1.35 + 45*local*(not shoulder)),0.36)),0.95,3.5))
    if shoulder: d=min(d,2.2)
    r=d/2
    if far_enough(x,y,r): pts.append((x,y,r,shoulder))
def cnt(x0,y0,x1,y1): return sum(1 for p in pts if x0<=p[0]<x1 and y0<=p[1]<y1)
best=max(((cnt(x,y,x+50,y+50),x,y) for x in range(930,1000,5) for y in range(1080,1260,5)))
print('densest 50x50 window',best, 'expected there', round(float(dens[best[2]:best[2]+50,best[1]:best[1]+50].sum()),1))
print('placed',len(pts), 'butt',sum(1 for p in pts if not p[3]), 'shoulder/arm',sum(1 for p in pts if p[3]))
# ---------- render log-ratio field ----------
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
    # irregular: main ellipse + optional small lobe
    def ell(cx_,cy_,rx,ry,th):
        t=np.linspace(0,2*np.pi,24); X=cx_+rx*np.cos(t)*np.cos(th)-ry*np.sin(t)*np.sin(th); Y=cy_+rx*np.cos(t)*np.sin(th)+ry*np.sin(t)*np.cos(th)
        dr.polygon([((X[i]-x0)*ss,(Y[i]-y0)*ss) for i in range(24)],fill=255)
    ell(x,y,r*asp,r/asp,ang)
    if d>1.6 and rng.random()<0.45:
        a2=rng.uniform(0,2*np.pi); ell(x+0.45*r*np.cos(a2),y+0.45*r*np.sin(a2),r*0.6,r*0.5,ang+1)
    m=np.array(im.resize((n,n),Image.BOX)).astype(np.float32)/255.
    m=cv2.GaussianBlur(m,(0,0),0.33)*a
    ys_,xs_=slice(max(y0,0),y0+n),slice(max(x0,0),x0+n)
    sub=m[(ys_.start-y0):(ys_.start-y0)+(ys_.stop-ys_.start),(xs_.start-x0):(xs_.start-x0)+(xs_.stop-xs_.start)]
    LR[ys_,xs_]+=sub[...,None]*np.log(col/REF)[None,None,:]
    A[ys_,xs_]=np.maximum(A[ys_,xs_],sub)
np.save('w/frk_LR.npy',LR.astype(np.float16)); np.save('w/frk_A.npy',A.astype(np.float16))
np.save('w/frk_pts.npy',np.array([(p[0],p[1],p[2],p[3]) for p in pts],np.float32))
vis=Kb.copy(); vis[dens>0]=vis[dens>0]*0.75+np.array([0,255,0])*0.25*np.clip(dens[dens>0]/0.0034,0,1)[:,None]
save(vis,'w/frk_density.png')
