"""assemble: bare lock + knee, cleanups, tuft wisps above the waistband, shared freckle field, bg clean."""
import sys; sys.path.insert(0,'tools')
from lib import *
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
B=load('w/B0c.png'); C=load('w/C0e.png')
Ca=load('w/C0a.png'); Cc=load('w/C0c.png')
A=np.load('w/hl_garmA.npy').astype(np.float32)
SKB=np.load('w/hl_skin_b.npy').astype(np.float32); SKC=np.load('w/hl_skin_c.npy').astype(np.float32)
Pb=np.load('w/hl_Pb.npy').astype(np.float32); Pc=np.load('w/hl_Pc.npy').astype(np.float32)
def box(x0,y0,x1,y1):
    m=np.zeros((H,W),bool); m[y0:y1,x0:x1]=True; return m
def repair(img, bad, sigma=2.5, region=None, keep_dark=True):
    """replace `bad` pixels with a normalised blur of the good pixels around them (dark ink excluded)"""
    L=lum(img)
    good=(~bad)&((L>95) if keep_dark else True)
    if region is not None: good&=cv2.dilate(region.astype(np.uint8),np.ones((15,15),np.uint8)).astype(bool)
    g=good.astype(np.float32)
    out=img.copy(); todo=bad.copy()
    for s in (sigma,sigma*2,sigma*4):
        num=cv2.GaussianBlur(img*g[...,None],(0,0),s); den=cv2.GaussianBlur(g,(0,0),s)
        ok=todo&(den>0.05)
        out[ok]=(num/np.maximum(den,1e-4)[...,None])[ok]; todo&=~ok
    w=cv2.GaussianBlur(bad.astype(np.float32),(0,0),0.5); w=np.maximum(w,bad)
    return img*(1-w[...,None])+out*w[...,None]

# 1. bare: thick face lock (same pixels as the clothed), merging into the bangs where the visor was
lb=np.load('w/lock_alpha_bare.npy').astype(np.float32)
B=B*(1-lb[...,None])+C*lb[...,None]
# 2. bare: near knee is her right knee -> no band-aid (same repaired knee as the clothed)
km=(np.abs(Cc-Ca).max(-1)>3)&box(755,1520,980,1820)
km=cv2.dilate(km.astype(np.uint8),np.ones((7,7),np.uint8)).astype(np.float32)
km=np.clip(cv2.GaussianBlur(km,(0,0),1.5)*1.3,0,1)
B=B*(1-km[...,None])+C*km[...,None]

# 3. cleanups
# 3a clothed: broken white sliver on the shorts' rear edge
L=lum(C); sat=C.max(-1)-C.min(-1)
reg=box(650,985,725,1060)&(A>0.3)
bad=reg&(L>185)&(sat<45)
bad=cv2.dilate(bad.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&reg&(L>120)
print('3a sliver px',bad.sum())
C=repair(C,bad,2.0,reg)
# 3c bare: red dotted stitch remnant on the upper arm (pale skin just above the sleeve tan line)
reg=box(722,552,772,585)
Lb=lum(B); dl=cv2.distanceTransform((Lb>=95).astype(np.uint8),cv2.DIST_L2,5)
reg&=(dl>4)
med=cv2.medianBlur(np.clip(B,0,255).astype(np.uint8),9).astype(np.float32)
rg=(B[...,0]-B[...,1])-(med[...,0]-med[...,1])
bad=reg&((rg>6)|((lum(med)-Lb)>8))
bad=cv2.dilate(bad.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&reg
print('3c stitch px',bad.sum())
B=repair(B,bad,2.5,reg)
# 3d heel: dark specks on the pale heel band (both)
for nm in ('C','B'):
    img=C if nm=='C' else B
    img,n=despeckle(img,box(690,2300,760,2370),thr=12,maxarea=20)
    print('3d heel specks',nm,n)
    if nm=='C': C=img
    else: B=img
# 3e bare: grey rim strip inside the hand's back edge where it overlaps the hip -> hand skin
def hand_rim(img):
    out=img.copy(); L=lum(img)
    for y in range(1070,1170):
        xs=np.nonzero(L[y,712:748]<90)[0]
        if len(xs)==0: continue
        runs=np.split(xs,np.nonzero(np.diff(xs)>1)[0]+1); r=runs[-1]
        xe=712+r[-1]
        ref=img[y,xe+5:xe+9].mean(0)
        for x in range(xe+1,xe+5):
            px=img[y,x]; sat=px.max()-px.min()
            if sat<50 or lum(px[None])[0]>lum(ref[None])[0]+6:
                t=np.clip((x-xe-0.5)/1.5,0,1)
                out[y,x]=px*(1-t)+ref*t if x==xe+1 else ref
    ch=(np.abs(out-img).max(-1)>1.5)
    vb=cv2.GaussianBlur(out,(0,0),sigmaX=0.5,sigmaY=2.0)
    w=cv2.GaussianBlur(ch.astype(np.float32),(0,0),0.7)[...,None]
    return out*(1-w)+vb*w
B=hand_rim(B)

# 3f both: second dark line (hair-strand edge) running 1-5 px beside the arm's back outline -> hair
def undouble_hair(img):
    out=img.copy(); L=lum(img); n=0
    for y in range(585,725):
        row=L[y,698:728]; xs=np.nonzero(row<95)[0]
        if len(xs)<2: continue
        runs=np.split(xs,np.nonzero(np.diff(xs)>1)[0]+1)
        if len(runs)<2: continue
        r0,r1=runs[-2],runs[-1]
        gap=r1[0]-r0[-1]-1
        if gap<1 or gap>5: continue
        a0=698+r0[0]; a1=698+r1[0]
        hair=img[y,a0-6:a0-1].mean(0)
        for x in range(a0-1,a1):
            t=1.0 if x>=a0 else 0.5
            out[y,x]=out[y,x]*(1-t)+hair*t
        n+=1
    ch=(np.abs(out-img).max(-1)>1.5)
    ch=cv2.dilate(ch.astype(np.uint8),np.ones((3,1),np.uint8)).astype(bool)
    vb=cv2.GaussianBlur(out,(0,0),sigmaX=0.6,sigmaY=3.0)
    w=cv2.GaussianBlur(ch.astype(np.float32),(0,0),0.7)[...,None]
    out=out*(1-w)+vb*w
    return out,n
C,n1=undouble_hair(C); B,n2=undouble_hair(B); print('3f undoubled rows',n1,n2)

# 4. a few cream wisps peeking above the waistband at the belly contour (spec 7c profile); same layer in both
rng=np.random.default_rng(1204)
Lc=lum(C)
def xin(y):  # inner edge of the front outline
    xs=np.nonzero(Lc[int(y),975:1010]<90)[0]
    return 975+xs[0] if len(xs) else 990
CORE=np.array([0xE4,0xD0,0xAA],np.float32); EDGE=np.array([0xC4,0xA8,0x86],np.float32)
eA=np.zeros((H,W),np.float32); cA=np.zeros((H,W),np.float32)
bases=[(969,1052),(973,1055),(977,1058),(980,1060),(983,1062),(975,1059),(985,1064)]
for (bx,by) in bases:
    th=np.deg2rad(-90+rng.uniform(8,28))   # up, leaning forward (toward +x, the belly contour)
    curl=np.deg2rad(rng.uniform(-4,4)); Ls=rng.uniform(6,11); n=10
    pts=[]; x,y=bx+rng.uniform(-1,1),by+2.0
    for i in range(n):
        pts.append((x,y)); x+=Ls/(n-1)*np.cos(th); y+=Ls/(n-1)*np.sin(th); th+=curl
    pts=np.array(pts,np.float32)
    lim=np.array([xin(p[1])+1.0 for p in pts]); pts[:,0]=np.minimum(pts[:,0],lim)
    wid=np.linspace(rng.uniform(0.8,1.05),0.2,n); a=rng.uniform(0.75,0.95)
    eA=np.maximum(eA,stroke(pts,wid+0.8)*0.55*a); cA=np.maximum(cA,stroke(pts,wid)*0.9*a)
np.save('w/wisps.npy',np.stack([eA,cA]).astype(np.float16))
def wisps(img,hide):
    e=eA*(1-hide); c=cA*(1-hide)
    o=img*(1-e[...,None])+EDGE*e[...,None]
    return o*(1-c[...,None])+CORE*c[...,None]
C=wisps(C,np.clip(A*1.5,0,1)); B=wisps(B,np.zeros_like(A))

# 5. the shared natural freckle field (spec 8)
skc=SKC*(A<0.05)
C=apply_freckles(C,Pc,skc,0.5); B=apply_freckles(B,Pb,SKB,0.5)

# 6. background
preC,preB=C.copy(),B.copy()
C,bgc,ic=bg_clean(C); B,bgb,ib=bg_clean(B)
# keep the navel piercing (silver ball + red gem) that the background flood would eat
pb=box(982,862,1006,906)
C[pb]=preC[pb]; B[pb]=preB[pb]
print('bg specks',len(ic),len(ib))
save(C,'w/C1.png'); save(B,'w/B1.png')
