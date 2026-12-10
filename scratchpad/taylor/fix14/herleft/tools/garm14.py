"""v14 clothed garment-edge repairs (after the composite, before the background clean)."""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
from lib import _g1d
import fixes14 as fx
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def line_centres(img, guess, y0, y1, thr=45, win=6):
    """per row: centre of the dark run nearest to the guessed x (guess: list of (x,y)); smoothed"""
    L=lum(img); gx=np.interp(np.arange(y0,y1),[p[1] for p in guess],[p[0] for p in guess])
    xs=[]
    for i,y in enumerate(range(y0,y1)):
        g=gx[i]; a=int(g-win); b=int(g+win)+1
        r=np.nonzero(L[y,a:b]<thr)[0]
        if not len(r): xs.append(np.nan); continue
        runs=np.split(r,np.nonzero(np.diff(r)>1)[0]+1)
        q=min(runs,key=lambda q: abs(a+q.mean()-g))
        lo=max(a+q[0]-1,0); hi=a+q[-1]+2
        w=np.clip((thr+60-L[y,lo:hi])/(thr+60),0,1)
        xs.append(lo+(w*np.arange(hi-lo)).sum()/max(w.sum(),1e-3))
    xs=np.array(xs,np.float32); ok=~np.isnan(xs)
    xs=np.interp(np.arange(len(xs)),np.nonzero(ok)[0],xs[ok]).astype(np.float32)
    # robust smoothing
    sm=_g1d(xs,2.5)
    bad=np.abs(xs-sm)>1.5
    xs[bad]=sm[bad]
    return _g1d(xs,2.0)
def clean_edge(img, guess, y0, y1, side, width=2.8, band=6, ref=8, thr=45):
    """side=-1: clean skin on the LEFT of the line, +1: on the right. Fringe pixels on that side are refilled from
    the skin beyond them; the line is re-stroked crisp along its smoothed centre."""
    xs=line_centres(img,guess,y0,y1,thr=thr)
    reg=np.zeros((H,W),bool); val=np.zeros((H,W),bool)
    sk=skinness(img)
    for i,y in enumerate(range(y0,y1)):
        xc=xs[i]
        for x in range(int(xc-width/2-band-ref-2),int(xc+width/2+band+ref+3)):
            d=(x+0.5-xc)*side
            if width/2-0.6<d<=width/2+band: reg[y,x]=True
            elif width/2+band<d<=width/2+band+ref and sk[y,x]>0.4: val[y,x]=True
    out=harmonic_fill(img,reg,val,iters=300)
    ln=stroke(np.stack([xs,np.arange(y0,y1,dtype=np.float32)],1),width)
    # taper the re-stroke in at both ends so it joins the existing line
    t=np.clip((yy-y0)/3.0,0,1)*np.clip((y1-1-yy)/3.0,0,1)
    out=out*(1-(ln*t)[...,None])+INK*(ln*t)[...,None]
    w=np.clip((yy-y0)/3.0,0,1)*np.clip((y1-1-yy)/3.0,0,1)
    w=np.maximum(w*reg,ln*t)
    return blend(img,out,w)
def cuff_gap(a):
    """left of the glove cuff: the shorts and the pale band continue to the cuff's own outline (x~851)"""
    b=a.copy(); dx=12; sy=-0.85
    for y in range(1058,1098):
        for x in range(841,851):
            ys=y-sy; y0_=int(np.floor(ys)); f=ys-y0_
            b[y,x]=a[y0_,x-dx]*(1-f)+a[y0_+1,x-dx]*f
    w=np.zeros((H,W),np.float32); w[1058:1098,841:851]=1
    w[:,841]*=0.5
    for k in range(3): w[1058+k]*=(k+1)/4.0; w[1097-k]*=(k+1)/4.0
    return blend(a,b,w)
def cuff_fill(a, y0=1058, y1=1096, x0=841, xr=852):
    """left of the glove cuff: each row of the shorts / cuff band / hem continues flat (its own colour, as the
    v12 cel shading does) from x0 to the glove's own outline; no copied texture, so no repeated fold line"""
    b=a.copy(); L=lum(a); w=np.zeros((H,W),np.float32)
    for y in range(y0,y1):
        v=np.median(a[y,x0-7:x0],0)
        b[y,x0:xr]=v; w[y,x0:xr]=1
        if xr-1>=x0: w[y,xr-1]=0.5
    w[:,x0]*=0.5
    for k in range(3): w[y0+k]*=(k+1)/4.0; w[y1-1-k]*=(k+1)/4.0
    return blend(a,b,w)
def speck_fill(a, region, valid_fn=None, it=300):
    valid=fx.dil(region,4)&~region
    if valid_fn is not None: valid&=valid_fn
    return harmonic_fill(a,region,valid,iters=it)
def col_centres(img, guess, x0, x1, thr=45, win=6):
    L=lum(img); gy=np.interp(np.arange(x0,x1),[p[0] for p in guess],[p[1] for p in guess])
    ys=[]
    for i,x in enumerate(range(x0,x1)):
        g=gy[i]; a=int(g-win); b=int(g+win)+1
        r=np.nonzero(L[a:b,x]<thr)[0]
        if not len(r): ys.append(np.nan); continue
        runs=np.split(r,np.nonzero(np.diff(r)>1)[0]+1)
        q=min(runs,key=lambda q: abs(a+q.mean()-g))
        lo=max(a+q[0]-1,0); hi=a+q[-1]+2
        w=np.clip((thr+60-L[lo:hi,x])/(thr+60),0,1)
        ys.append(lo+(w*np.arange(hi-lo)).sum()/max(w.sum(),1e-3))
    ys=np.array(ys,np.float32); ok=~np.isnan(ys)
    ys=np.interp(np.arange(len(ys)),np.nonzero(ok)[0],ys[ok]).astype(np.float32)
    sm=_g1d(ys,2.5); bad=np.abs(ys-sm)>1.5; ys[bad]=sm[bad]
    return _g1d(ys,2.0)
def clean_edge_h(img, guess, x0, x1, width=3.0, below=5, ref=7, rim_above=True):
    """near-horizontal line: re-stroked along its smoothed centre; the skin fringe BELOW refilled; the light rim
    band ABOVE redrawn as one smooth gradient"""
    ys=col_centres(img,guess,x0,x1)
    sk=skinness(img); L=lum(img)
    reg=np.zeros((H,W),bool); val=np.zeros((H,W),bool)
    for i,x in enumerate(range(x0,x1)):
        yc=ys[i]
        for y in range(int(yc-2),int(yc+width/2+below+ref+2)):
            d=(y+0.5-yc)
            if width/2-0.6<d<=width/2+below: reg[y,x]=True
            elif width/2+below<d<=width/2+below+ref and sk[y,x]>0.4: val[y,x]=True
    out=harmonic_fill(img,reg,val,iters=300)
    if rim_above:
        for i,x in enumerate(range(x0,x1)):
            yc=ys[i]; top=yc-width/2
            cand=[img[y,x] for y in range(int(top-6),int(top)) if L[y,x]>185]
            if not cand: continue
            rc=np.mean(cand,0)
            outer=img[int(top-7),x]
            for y in range(int(top-6),int(np.ceil(top))):
                d=top-(y+0.5)
                if d<0: continue
                a=float(np.clip(3.6-d,0,1))
                out[y,x]=rc*a+outer*(1-a)
    ln=stroke(np.stack([np.arange(x0,x1,dtype=np.float32),ys],1),width)
    t=np.clip((xx-x0)/3.0,0,1)*np.clip((x1-1-xx)/3.0,0,1)
    out=out*(1-(ln*t)[...,None])+INK*(ln*t)[...,None]
    w=np.zeros((H,W),np.float32)
    w[int(ys.min()-9):int(ys.max()+width+below+3),x0:x1]=1
    w*=t
    return blend(img,out,w)
def signed_dist(xs_, ys_, box_):
    """signed distance to a polyline (dense), positive on the side of the normal (-ty, tx) with t pointing +x"""
    x0,y0,x1,y1=box_
    P=np.stack([xs_,ys_],1).astype(np.float32)
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)
    N=np.stack([-T[:,1],T[:,0]],1)
    gy,gx=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    Q=np.stack([gx.ravel()+0.5,gy.ravel()+0.5],1)
    best=np.full(len(Q),1e9,np.float32); sd=np.zeros(len(Q),np.float32); idx=np.zeros(len(Q),np.int32)
    for i in range(0,len(P),8):
        Pi=P[i:i+8]
        dd=((Q[:,None,:]-Pi[None,:,:])**2).sum(-1)
        j=dd.argmin(1); m=dd[np.arange(len(Q)),j]
        upd=m<best; best[upd]=m[upd]; idx[upd]=i+j[upd]
    v=Q-P[idx]; sd=(v*N[idx]).sum(1)
    D=np.full((H,W),99.0,np.float32); D[y0:y1,x0:x1]=sd.reshape(gy.shape)
    I=np.full((H,W),-1,np.int32); I[y0:y1,x0:x1]=idx.reshape(gy.shape)
    return D,I
def restroke_diag(img, guess, x0, x1, hw=1.75, near_rim=4.6, far_from=None, box_pad=14, end_taper=4.0, thr=45, limit=None, ys=None, far_mode='harmonic'):
    """aliased diagonal ink line with a light rim band on its + side: the band is rebuilt from its own median
    colour profile across the line (so it keeps its look) at sub-pixel distance, the ink is re-stroked AA'd,
    and the skin fringe on the - side is refilled. Columns x0..x1 only, tapered in at both ends."""
    if ys is None: ys=col_centres(img,guess,x0,x1,thr=thr)
    xe=np.arange(x0-12,x1+12,0.25,dtype=np.float32)
    k0=np.polyfit(np.arange(x0,x0+8),ys[:8],1); k1=np.polyfit(np.arange(x1-8,x1),ys[-8:],1)
    ye=np.where(xe<x0,np.polyval(k0,xe),np.where(xe>x1-1,np.polyval(k1,xe),np.interp(xe,np.arange(x0,x1),ys)))
    bx=(x0-box_pad,int(ys.min())-box_pad,x1+box_pad,int(ys.max())+box_pad)
    D,I=signed_dist(xe,ye,bx)
    inx=(xx>=x0)&(xx<x1)
    # 1) - side fringe: harmonic fill from the skin beyond
    reg_f=inx&(D>-hw-2.6)&(D<-hw+0.6)
    val_f=inx&(D<=-hw-2.6)&(D>-hw-7)&(skinness(img)>0.4)
    if far_from is not None: reg_f&=(xx>=far_from); val_f&=(xx>=far_from)
    if far_mode=='harmonic':
        out=harmonic_fill(img,reg_f,val_f,iters=300)
    else:
        # extrude the skin just beyond the fringe along the line normal (keeps crossing edges such as a strap mark)
        P=np.stack([xe,ye],1).astype(np.float32); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)
        N=np.stack([-T[:,1],T[:,0]],1)
        out=img.copy(); py,px=np.nonzero(reg_f)
        for y_,x_ in zip(py,px):
            i=I[y_,x_]; s_=P[i]+N[i]*(-hw-3.4)
            sx,sy=s_[0]-0.5,s_[1]-0.5; ix,iy=int(np.floor(sx)),int(np.floor(sy)); fx_,fy_=sx-ix,sy-iy
            out[y_,x_]=(img[iy,ix]*(1-fx_)*(1-fy_)+img[iy,ix+1]*fx_*(1-fy_)+img[iy+1,ix]*(1-fx_)*fy_+img[iy+1,ix+1]*fx_*fy_)
    # 2) + side rim: median colour per 0.5 px distance bin, then fade into the skin refilled from beyond
    reg_n=inx&(D>hw-0.6)&(D<hw+near_rim+2.0)
    val_n=inx&(D>=hw+near_rim+2.0)&(D<hw+near_rim+8)&(skinness(img)>0.4)
    sk_fill=harmonic_fill(img,reg_n,val_n,iters=300)
    bins=np.arange(hw-0.5,hw+near_rim+0.01,0.5)
    prof=[]
    for b in bins:
        m=inx&(np.abs(D-b)<0.25)
        prof.append(np.median(img[m],0) if m.sum()>3 else np.array([200,192,198],np.float32))
    prof=np.array(prof,np.float32)
    # drop the AA blend at the ink edge from the profile: first bins replaced by the first light bin
    Lp=prof@np.array([0.299,0.587,0.114],np.float32)
    first=int(np.argmax(Lp>170)); prof[:first]=prof[first]
    dn=np.clip(D,bins[0],bins[-1])
    rimc=np.stack([np.interp(dn,bins,prof[:,c]) for c in range(3)],-1)
    a=np.clip((hw+near_rim+0.8-D)/1.6,0,1)
    nr=rimc*a[...,None]+sk_fill*(1-a[...,None])
    out=np.where(reg_n[...,None],nr,out)
    # 3) ink
    ia=np.clip(hw+0.5-np.abs(D),0,1)*inx
    out=out*(1-ia[...,None])+INK*ia[...,None]
    w=((D>-hw-3.2)&(D<hw+near_rim+2.6)&inx).astype(np.float32)
    w*=np.clip((xx-x0)/end_taper,0,1)*np.clip((x1-1-xx)/end_taper,0,1)
    w=cv2.GaussianBlur(w,(0,0),0.6)*((D>-hw-3.2)&(D<hw+near_rim+2.6))
    if limit is not None: w=w*limit
    return blend(img,out,w), (D,I,prof)
def restroke_thin(img, guess, x0, x1, hw=0.8, thr=110, win=4, end_taper=4.0, col=None, side_off=2.6, ys=None):
    """thin near-horizontal line between two flat fills: both sides are extruded along the normal from just beyond
    the line, the two fills meet at a sub-pixel edge and the line is re-drawn AA'd along its smoothed centre"""
    if ys is None: ys=col_centres(img,guess,x0,x1,thr=thr,win=win)
    xe=np.arange(x0-12,x1+12,0.25,dtype=np.float32)
    k0=np.polyfit(np.arange(x0,x0+6),ys[:6],1); k1=np.polyfit(np.arange(x1-6,x1),ys[-6:],1)
    ye=np.where(xe<x0,np.polyval(k0,xe),np.where(xe>x1-1,np.polyval(k1,xe),np.interp(xe,np.arange(x0,x1),ys)))
    bx=(x0-6,int(ys.min())-8,x1+6,int(ys.max())+9)
    D,I=signed_dist(xe,ye,bx)
    P=np.stack([xe,ye],1).astype(np.float32); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)
    N=np.stack([-T[:,1],T[:,0]],1)
    reg=(np.abs(D)<hw+side_off-0.3)&(xx>=x0)&(xx<x1)
    def samp(px,py):
        sx,sy=px-0.5,py-0.5; ix,iy=int(np.floor(sx)),int(np.floor(sy)); fx_,fy_=sx-ix,sy-iy
        return (img[iy,ix]*(1-fx_)*(1-fy_)+img[iy,ix+1]*fx_*(1-fy_)+img[iy+1,ix]*(1-fx_)*fy_+img[iy+1,ix+1]*fx_*fy_)
    out=img.copy()
    if col is None:
        cl=[img[int(round(ys[i]))+dy,x0+i] for i in range(len(ys)) for dy in (0,)]
        col=np.median(np.array(cl),0)
    for y_,x_ in zip(*np.nonzero(reg)):
        i=I[y_,x_]; d=D[y_,x_]
        a=samp(*(P[i]-N[i]*(hw+side_off))); b=samp(*(P[i]+N[i]*(hw+side_off)))
        cov=np.clip(d+0.5,0,1)            # side + coverage
        base=a*(1-cov)+b*cov
        la=np.clip(hw+0.5-abs(d),0,1)
        out[y_,x_]=base*(1-la)+col*la
    w=reg.astype(np.float32)*np.clip((xx-x0)/end_taper,0,1)*np.clip((x1-1-xx)/end_taper,0,1)
    return blend(img,out,w), ys
def edge_rows(img, guess, x0, x1, lo=110, hi=185, mid=150, win=5):
    """per column: sub-pixel row where a dark fill above turns into a light fill below (last crossing in window)"""
    L=lum(img); gy=np.interp(np.arange(x0,x1),[p[0] for p in guess],[p[1] for p in guess]); es=[]
    for i,x in enumerate(range(x0,x1)):
        g=int(round(gy[i])); e=np.nan
        for y in range(g+win,g-win,-1):
            if L[y,x]<mid<=L[y+1,x]:
                e=y+(mid-L[y,x])/max(L[y+1,x]-L[y,x],1)+0.5; break
        es.append(e)
    es=np.array(es,np.float32); ok=~np.isnan(es)
    es=np.interp(np.arange(len(es)),np.nonzero(ok)[0],es[ok]).astype(np.float32)
    sm=_g1d(es,2.5); bad=np.abs(es-sm)>1.2; es[bad]=sm[bad]
    return _g1d(es,2.0)
def restroke_edge(img, ys, x0, x1, hw=1.6, fill_w=4.0, shadow=0.10, sh_len=2.2, end_taper=4.0, side=+1):
    """ink line on the edge of a flat shape (e.g. a strap) over skin: the skin side (sign `side`) is refilled
    from the skin beyond (removing doubled lines / ghost edges), given a soft contact shadow, and the ink is
    re-stroked AA'd along the given centres"""
    xe=np.arange(x0-12,x1+12,0.25,dtype=np.float32)
    k0=np.polyfit(np.arange(x0,x0+6),ys[:6],1); k1=np.polyfit(np.arange(x1-6,x1),ys[-6:],1)
    ye=np.where(xe<x0,np.polyval(k0,xe),np.where(xe>x1-1,np.polyval(k1,xe),np.interp(xe,np.arange(x0,x1),ys)))
    bx=(x0-8,int(ys.min())-10,x1+8,int(ys.max())+12)
    D,I=signed_dist(xe,ye,bx); D=D*side
    inx=(xx>=x0)&(xx<x1)
    reg=inx&(D>hw-0.7)&(D<hw+fill_w)
    val=inx&(D>=hw+fill_w)&(D<hw+fill_w+6)&(skinness(img)>0.4)
    out=harmonic_fill(img,reg,val,iters=300)
    sh=np.exp(-np.clip(D-hw,0,None)/sh_len)*shadow*(D>hw-0.7)*inx
    out=out*(1-sh[...,None])
    ia=np.clip(hw+0.5-np.abs(D),0,1)*inx
    out=out*(1-ia[...,None])+INK*ia[...,None]
    w=(inx&(D>-hw-0.6)&(D<hw+fill_w+0.5)).astype(np.float32)
    w*=np.clip((xx-x0)/end_taper,0,1)*np.clip((x1-1-xx)/end_taper,0,1)
    return blend(img,out,w)
def rim_rebuild(img, y0, y1, xlo, xhi, hw=1.8, rim_w=7.5, skin_from=3.0, end_taper=5.0, thr=60, prof=None):
    """near-vertical outline with the body on its LEFT (a back contour): the light rim band inside it is
    re-rendered from its own median cross-profile at sub-pixel distance (removes ghost lines, dots and lumps
    along its inner edge); the ink itself is not touched"""
    L=lum(img); ys=np.arange(y0,y1); xs=[]
    for y in ys:
        r=np.nonzero(L[y,xlo:xhi]<thr)[0]; rr=np.split(r,np.nonzero(np.diff(r)>1)[0]+1); q=rr[-1]
        lo=xlo+q[0]-1; hi=xlo+q[-1]+2; w=np.clip(130-L[y,lo:hi],0,None)
        xs.append(lo+(w*np.arange(hi-lo)).sum()/w.sum()+0.5)
    xs=np.array(xs,np.float32); sm=_g1d(xs,3.0); bad=np.abs(xs-sm)>1.0; xs[bad]=sm[bad]; xs=_g1d(xs,2.5)
    ye=np.arange(y0-10,y1+10,0.25,dtype=np.float32)
    k0=np.polyfit(ys[:8],xs[:8],1); k1=np.polyfit(ys[-8:],xs[-8:],1)
    xe=np.where(ye<y0,np.polyval(k0,ye),np.where(ye>y1-1,np.polyval(k1,ye),np.interp(ye,ys,xs)))
    bx=(int(xs.min())-int(rim_w)-16,y0-4,int(xs.max())+6,y1+4)
    D,I=signed_dist(xe,ye,bx)            # tangent points down (+y): normal (-ty,tx) points to -x = inside
    iny=(yy>=y0)&(yy<y1)
    zone=iny&(D>hw+0.25)&(D<hw+rim_w+skin_from)
    val=iny&(D>=hw+rim_w+skin_from)&(D<hw+rim_w+skin_from+6)&(skinness(img)>0.4)
    skf=harmonic_fill(img,zone,val,iters=300)
    if prof is None:
        bins=np.arange(hw+0.25,hw+rim_w+0.01,0.5); pr=[]
        for bv in bins:
            m=iny&(np.abs(D-bv)<0.25); pr.append(np.median(img[m],0))
        prof=(bins,np.array(pr,np.float32))
    bins,pr=prof
    dn=np.clip(D,bins[0],bins[-1])
    rimc=np.stack([np.interp(dn,bins,pr[:,ch]) for ch in range(3)],-1)
    a=np.clip((hw+rim_w+0.6-D)/1.6,0,1)
    out=np.where(zone[...,None],rimc*a[...,None]+skf*(1-a[...,None]),img)
    w=zone.astype(np.float32)*np.clip((yy-y0)/end_taper,0,1)*np.clip((y1-1-yy)/end_taper,0,1)
    return blend(img,out,w),prof
