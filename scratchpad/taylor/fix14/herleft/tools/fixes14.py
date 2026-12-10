"""v14 local repairs on the TAN layers (before the pale map). Each function returns a new image and never
touches ink pixels unless it is the function's job to redraw that line."""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
RIM=np.array([200,192,198],np.float32)
def box(x0,y0,x1,y1):
    m=np.zeros((H,W),bool); m[y0:y1,x0:x1]=True; return m
def dil(m,r):
    return cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))).astype(bool)
def skinlike(a):
    return skinness(a)>0.35

# ---------------- gluteal fold: no highlight wedge, a dark tucked crease ----------------
def fold(K):
    """the two rim bands taper to the cusp of the fold instead of merging into a pale wedge; short tapered crease"""
    L=lum(K); R,G,B=K[...,0],K[...,1],K[...,2]
    bx=box(912,1250,992,1345)
    ink=bx&(L<90)
    d=cv2.distanceTransform((~ink).astype(np.uint8),cv2.DIST_L2,5)
    n,lab=cv2.connectedComponents((bx&~ink).astype(np.uint8),connectivity=4)
    inter=(lab==lab[1300,930])&bx
    lv=np.clip((B-R+70)/40,0,1)
    wt=2.6+11.5*np.clip(np.abs(yy-1297.5)/40.0,0,1)**1.2
    reg=inter&(lv>0.12)&(d>wt-0.5)&(L>95)
    reg=dil(reg,1)&inter&(d>wt-1.0)&(L>95)
    valid=inter&~reg&(lv<0.08)&skinlike(K)
    f=harmonic_fill(K,reg,valid,iters=500)
    a=np.clip((wt+0.5-d)/1.2,0,1)
    out=K.copy()
    m=reg
    out[m]=(f*(1-a[...,None])+K*a[...,None])[m]
    c=np.array([(964.0,1297.7),(959,1297.2),(953,1296.4),(947,1295.6),(943,1295.1)],np.float32)
    cc=catmull(c,12)
    sh=cv2.GaussianBlur(stroke(cc,np.linspace(3.0,0.8,len(cc))),(0,0),1.5)*inter
    out=out*(1-0.08*np.clip(sh*1.5,0,1)[...,None])
    cr=stroke(cc,np.interp(np.linspace(0,1,len(cc)),[0,0.3,1],[1.7,1.3,0.3]))*inter
    CR=np.array([138,78,62],np.float32)
    out=blend(out,CR,cr*0.85)
    return out

# ---------------- back-thigh notch + residual line: slanted vertical interpolation ----------------
def notch(K, a=1394, b=1406, x0=838):
    L=lum(K); out=K.copy()
    def inkx(y):
        r=np.nonzero(L[y,930:985]<95)[0]
        return 930+r[0] if len(r) else None
    e_a=inkx(a); e_b=inkx(b)
    s=(e_b-e_a)/float(b-a)
    for y in range(a+1,b):
        t=(y-a)/float(b-a); e=int(round(e_a+s*(y-a)))
        for x in range(x0,e-1):
            xa=x+s*(a-y); xb=x+s*(b-y)
            ia=int(np.floor(xa)); fa=xa-ia; ib=int(np.floor(xb)); fb=xb-ib
            A=K[a,ia]*(1-fa)+K[a,ia+1]*fa; B=K[b,ib]*(1-fb)+K[b,ib+1]*fb
            out[y,x]=A*(1-t)+B*t
    return out

# ---------------- light halo around the band-aid ----------------
def bandaid_halo(K):
    L=lum(K); R,G,B=K[...,0],K[...,1],K[...,2]
    bx=box(762,1612,860,1735)
    beige=bx&(G/np.maximum(R,1)>0.80)&(L>140)&(R-B<75)
    dark=bx&(L<100)
    n,lab,st,_=cv2.connectedComponentsWithStats(beige.astype(np.uint8),8)
    big=np.isin(lab,[i for i in range(1,n) if st[i,4]>200])
    ba=cv2.morphologyEx((big|(dark&dil(big,4))).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)).astype(bool)
    # fill holes
    ff=np.zeros((H+2,W+2),np.uint8); inv=(~ba).astype(np.uint8)*255
    tmp=inv.copy(); cv2.floodFill(tmp,ff,(0,0),0); ba=ba|(tmp>0)
    d=cv2.distanceTransform((~ba).astype(np.uint8),cv2.DIST_L2,5)
    ring=(d>0)&(d<=4.5)&bx
    lav=(B>R-45)
    sk=skinlike(K)&~lav
    valid=(d>4.5)&(d<10)&sk&bx
    num=cv2.GaussianBlur(K*valid[...,None],(0,0),4); den=cv2.GaussianBlur(valid.astype(np.float32),(0,0),4)[...,None]
    ref=num/np.maximum(den,1e-4); Lr=lum(ref)
    reg=ring&(L>Lr-5)&~lav&(den[...,0]>0.05)
    out=harmonic_fill(K,reg,valid,iters=300)
    return out, int(reg.sum())

# ---------------- nostril stroke (no nostril in the side views) ----------------
def nostril(K):
    L=lum(K); out=K.copy()
    xo=np.full(H,0.0)
    for y in range(330,362):
        r=np.nonzero(L[y,680:730]<90)[0]
        if len(r):
            runs=np.split(r,np.nonzero(np.diff(r)>1)[0]+1)
            pred=697+(y-340)*0.6
            best=min(runs,key=lambda q: abs(680+q.mean()-pred))
            xo[y]=680+best[-1]
    bx=box(700,336,730,354)
    right=(xx>xo[:,None]+3.5)
    med=cv2.GaussianBlur(np.where(bx&right,L,0).astype(np.float32),(0,0),5)/np.maximum(cv2.GaussianBlur((bx&right).astype(np.float32),(0,0),5),1e-3)
    reg=bx&right&(L<med-6)
    reg=dil(reg,1)&bx&right
    valid=box(696,330,736,360)&right&~reg&skinlike(K)
    out=harmonic_fill(out,reg,valid,iters=300)
    return out, int(reg.sum())

# ---------------- underbust: stray dashes out, crease redrawn from the contour corner ----------------
def underbust(K):
    L=lum(K); out=K.copy()
    bx=box(682,637,699,647)
    med=cv2.medianBlur(np.clip(L,0,255).astype(np.uint8),9).astype(np.float32)
    reg=bx&(L<med-10)
    reg=dil(reg,1)&bx
    valid=box(676,630,705,656)&~reg&skinlike(K)&(L>120)
    out=harmonic_fill(out,reg,valid,iters=300)
    col=np.array([48,14,9],np.float32)
    pts=np.array([(680.0,641.9),(684,642.5),(688,643.3),(692,644.1),(696,644.9),(700,645.6),(704,646.0)],np.float32)
    cc=catmull(pts,10)
    m=stroke(cc,np.interp(np.linspace(0,1,len(cc)),[0,0.15,0.5,0.8,1],[2.0,1.5,1.3,1.8,2.0]))
    m*=np.where(xx>700,np.clip((705-xx)/5.0,0,1),1.0)
    out=out*(1-m[...,None])+col*m[...,None]
    return out, int(reg.sum()), col

# ---------------- bare back-of-shoulder: skin to the contour with a thin rim ----------------
def shoulder_rim(K, log=True, y0=466, y1=570):
    """bare back-of-shoulder: everything between the solid skin and the OUTER contour line (wide lavender band,
    inner ghost line, dark pixel) becomes skin continued from inside, with a thin rim against the contour"""
    L=lum(K); R,G,B=K[...,0],K[...,1],K[...,2]
    sk=skinness(K)
    solid=(sk>0.6)&(B<R-55)&(L>120)
    reg=np.zeros((H,W),bool); lcx=np.full(H,np.nan); wrow=np.zeros(H,np.float32); lw=np.ones((H,W),np.float32)
    def runs_at(y):
        r=np.nonzero(L[y,925:985]<95)[0]
        if not len(r): return []
        return [(925+q[0],925+q[-1]) for q in np.split(r,np.nonzero(np.diff(r)>1)[0]+1) if L[y,925+q].min()<70]
    r0=[q for q in runs_at(520) if L[520,q[0]:q[1]+1].min()<35]
    lcx[520]=r0[0][0]
    for rng_ in (range(521,y1),range(519,y0-1,-1)):
        prev=lcx[520]
        for y in rng_:
            rr=runs_at(y)
            if not rr: lcx[y]=prev; continue
            q=min(rr,key=lambda q: abs(q[0]-prev))
            if abs(q[0]-prev)<=4: prev=q[0]
            lcx[y]=prev
    for y in range(y0,y1):
        lc=int(lcx[y])
        x=lc-1
        while x>lc-26 and not (solid[y,x] and solid[y,x-1] and solid[y,x-2]): x-=1
        sx=x+1
        if lc-sx>4:
            reg[y,sx-7:lc-1]=True; lw[y,sx-7:sx]=np.linspace(0.15,1,7)
        wrow[y]=lc-sx
    reg=dil(reg,1)&(xx<np.nan_to_num(lcx,nan=0)[:,None]-1)&(yy>=y0)&(yy<y1)
    valid=solid&~dil(reg,1)&box(870,y0-8,975,y1+8)
    f=harmonic_fill(K,reg,valid,iters=600)
    # thin rim
    out=f.copy()
    d=xx-np.nan_to_num(lcx,nan=-99)[:,None]   # negative inside
    ar=np.clip((d+3.9)/2.0,0,1)*(d<-0.5)*reg
    out=blend(out,RIM,ar*0.9)
    # ramp in at the top and bottom
    wy=np.clip((yy-y0)/8.0,0,1)*np.clip((y1-yy)/8.0,0,1)
    out=blend(K,out,wy*reg*cv2.GaussianBlur(lw,(0,0),1.0))
    if log: print('shoulder band px',int(reg.sum()),'widths',[int(wrow[y]) for y in range(y0,y1,10)])
    return out

# ---------------- bare hand: halo (pale strip) left of the hand outline ----------------
def hand_halo(K):
    L=lum(K); out=K.copy()
    bx=box(812,1128,846,1210)
    xo=np.full(H,np.nan)
    for y in range(1128,1210):
        r=np.nonzero(L[y,815:870]<90)[0]
        if len(r): xo[y]=815+r[0]
    reg=np.zeros((H,W),bool)
    med=cv2.medianBlur(np.clip(L,0,255).astype(np.uint8),15).astype(np.float32)
    for y in range(1128,1210):
        if np.isnan(xo[y]): continue
        e=int(xo[y])
        for x in range(e-6,e-1):
            if L[y,x]>med[y,e-14]+4: reg[y,x]=True
    valid=bx&~reg&skinlike(K)&(xx<np.nan_to_num(xo,nan=0)[:,None]-1)
    out=harmonic_fill(out,reg,valid,iters=300)
    return out,int(reg.sum())

# ---------------- re-ink: make browned / thin outlines black and crisp, keeping their shape ----------------
def reink(K, region, gain=1.45, thr=16, core_max=125, min_area=6):
    L=lum(K)
    med=cv2.medianBlur(np.clip(L,0,255).astype(np.uint8),11).astype(np.float32)
    line=region&(L<med-thr)
    n,lab,st,_=cv2.connectedComponentsWithStats(line.astype(np.uint8),8)
    keep=np.zeros(n,bool)
    for i in range(1,n):
        if st[i,4]>=min_area and L[lab==i].min()<core_max: keep[i]=True
    line=keep[lab]
    line=dil(line,1)&region
    nl=(~line)&region
    num=cv2.GaussianBlur(K*nl[...,None],(0,0),2.5); den=cv2.GaussianBlur(nl.astype(np.float32),(0,0),2.5)[...,None]
    ref=np.where(den>0.02,num/np.maximum(den,1e-4),K)
    Lr=lum(ref)
    a=np.clip((Lr-L)/np.maximum(Lr-18,1),0,1)
    a2=np.clip(a*gain,0,1)
    out=K.copy()
    o=INK*a2[...,None]+ref*(1-a2[...,None])
    sel=line&(a2>a)
    out[sel]=o[sel]
    return out,int(sel.sum())

# ---------------- de-block: remove 8x8 compression blocks in flat skin, keep cel edges and ink ----------------
def deblock(K, region, passes=2):
    L=lum(K)
    ink=L<120
    far=cv2.distanceTransform((~ink).astype(np.uint8),cv2.DIST_L2,5)>2.5
    reg=region&far&skinlike(K)
    out=K.copy()
    src=np.clip(K,0,255).astype(np.uint8)
    for p in range(passes):
        src=cv2.bilateralFilter(src,9,10,3.0)
    f=src.astype(np.float32)
    w=cv2.GaussianBlur(reg.astype(np.float32),(0,0),1.0)*reg
    return blend(out,f,w)

# ---------------- bare bangs: crisper strand lines and highlight ----------------
def sharpen(K, region, amount=0.8, sigma=1.2, clamp=None):
    b=cv2.GaussianBlur(K,(0,0),sigma)
    s=np.clip(K+amount*(K-b),0,255)
    if clamp is not None:
        # halo-free: no pixel may go past the local min/max of the input (no bright fringe beside a line)
        k=np.ones((2*clamp+1,2*clamp+1),np.uint8)
        s=np.clip(s,cv2.erode(K,k),cv2.dilate(K,k))
    w=cv2.GaussianBlur(region.astype(np.float32),(0,0),1.5)
    return blend(K,s,w)
