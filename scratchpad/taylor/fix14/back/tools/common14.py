import numpy as np, cv2
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D=S+'/fix14/back'
ST=D+'/stages'
W,H=1664,2496
P={'c13':S+'/fix13/back/clothed_v13.png','b13':S+'/fix13/back/bare_v13.png',
   'c12':'/home/user/kyoko-agent/taylor/back_v12.png','b12':'/home/user/kyoko-agent/taylor/bare_v12/back_bare.png'}
def load(p):
    p=P.get(p,p); return np.array(Image.open(p).convert('RGB')).astype(np.float32)
def save(a,p): Image.fromarray(np.clip(a+0.5,0,255).astype(np.uint8)).save(p)
def poly(pts):
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).polygon([tuple(map(float,p)) for p in pts],fill=255)
    return np.array(im)>127
def box(x0,y0,x1,y1):
    m=np.zeros((H,W),bool); m[y0:y1,x0:x1]=True; return m
def feather(m,s): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s) if s>0 else m.astype(np.float32)
def dil(m,r):
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)); return cv2.dilate(m.astype(np.uint8),k)>0
def ero(m,r):
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)); return cv2.erode(m.astype(np.uint8),k)>0
def blend(a,b,w):
    w=w[...,None] if w.ndim==2 else w; return a*(1-w)+b*w
def lum(a): return a.mean(2)
def sat(a): return a.max(2)-a.min(2)
BG=np.array([203,202,202],np.float32)
INK=np.array([20,11,14],np.float32)
def stage_load(n):
    return load(f'{ST}/C_{n}.png'), load(f'{ST}/B_{n}.png')
def stage_save(n,C,B):
    save(C,f'{ST}/C_{n}.png'); save(B,f'{ST}/B_{n}.png')
def isbg(img,tol=6): return (np.abs(img-BG).max(2)<tol)
def gap_runs(img,x0,x1,y0,y1,maxlen=4,ink_side='right',tol=6):
    """bg-grey runs of length<=maxlen inside rows, with ink on ink_side and non-bg non-ink on the other side"""
    bg=isbg(img,tol); l=lum(img); M=np.zeros((H,W),bool)
    for y in range(y0,y1):
        x=x0
        while x<x1:
            if bg[y,x]:
                s=x
                while x<x1 and bg[y,x]: x+=1
                e=x  # run s..e-1
                if e-s<=maxlen and s-1>=0 and e<W:
                    L,R=l[y,s-1],l[y,e]
                    if ink_side=='right' and R<110 and L>120 and not bg[y,s-1]: M[y,s:e]=True
                    if ink_side=='left' and L<110 and R>120 and not bg[y,e]: M[y,s:e]=True
                    if ink_side=='both' and L<110 and R<110: M[y,s:e]=True
            else: x+=1
    return M
def neighbor_fill(img,mask,r=2,excl=None):
    """replace masked pixels by mean of unmasked neighbours (within r), iterating outward"""
    out=img.copy(); m=mask.copy(); ex=m if excl is None else (m|excl)
    valid=(~ex).astype(np.float32)
    for it in range(6):
        if not m.any(): break
        k=2*r+1
        num=cv2.boxFilter(out*valid[...,None],-1,(k,k),normalize=False)
        den=cv2.boxFilter(valid,-1,(k,k),normalize=False)
        ok=m&(den>0.5)
        out[ok]=num[ok]/den[ok][:,None]
        valid[ok]=1; m&=~ok
    return out
def olive(img):
    return (img[...,1]-img[...,0]>-12)&(sat(img)>30)&(lum(img)>100)&(img[...,2]<img[...,1]-25)
def catmull(pts,n=12):
    P=np.array(pts,np.float64)
    if len(P)<3: 
        t=np.linspace(0,1,n*max(1,len(P)-1)+1)[:,None]; return P[0]*(1-t)+P[-1]*t
    P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        for t in np.linspace(0,1,n,endpoint=False):
            t2,t3=t*t,t*t*t
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t2+(-p0+3*p1-3*p2+p3)*t3))
    out.append(P[-2]); return np.array(out)
def stroke_cov(pts,widths,n=12,shape=(None,None)):
    """coverage map (H,W) of a smooth stroke through pts with widths per point (interpolated along arc)"""
    C=catmull(pts,n); wpts=np.array(widths,np.float64)
    # interpolate widths along control-point index
    idx=np.linspace(0,len(pts)-1,len(C)); wc=np.interp(idx,np.arange(len(pts)),wpts)
    x0=int(np.floor(C[:,0].min()-wpts.max()-3)); x1=int(np.ceil(C[:,0].max()+wpts.max()+3))
    y0=int(np.floor(C[:,1].min()-wpts.max()-3)); y1=int(np.ceil(C[:,1].max()+wpts.max()+3))
    x0=max(x0,0); y0=max(y0,0); x1=min(x1,W); y1=min(y1,H)
    yy,xx=np.mgrid[y0:y1,x0:x1]; px=xx+0.5-0.5; py=yy+0.5-0.5
    cov=np.zeros(yy.shape)
    for i in range(len(C)-1):
        a=C[i]; b=C[i+1]; ab=b-a; L2=max((ab**2).sum(),1e-9)
        t=np.clip(((px-a[0])*ab[0]+(py-a[1])*ab[1])/L2,0,1)
        dx=px-(a[0]+t*ab[0]); dy=py-(a[1]+t*ab[1]); d=np.sqrt(dx*dx+dy*dy)
        w=wc[i]*(1-t)+wc[i+1]*t
        cov=np.maximum(cov,np.clip(w/2+0.5-d,0,1))
    M=np.zeros((H,W),np.float32); M[y0:y1,x0:x1]=cov; return M
def paint(img,cov,color,mode='over'):
    c=np.array(color,np.float32)
    if mode=='darken':
        out=img*(1-cov[...,None])+c*cov[...,None]; img[:]=np.minimum(img,out)
    else:
        img[:]=img*(1-cov[...,None])+c*cov[...,None]
def trace_v(img,y0,y1,xguess,half=6,thr=150):
    """trace a near-vertical dark line: for each row, darkness-weighted centroid within +-half of the previous centre.
    returns list of (x,y,width_est)"""
    l=lum(img); out=[]; xc=float(xguess)
    for y in range(y0,y1):
        a=int(round(xc-half)); b=int(round(xc+half))+1
        d=np.clip(thr-l[y,a:b],0,None)
        if d.sum()<1: out.append((xc,y,0)); continue
        xs=np.arange(a,b); xc=(d*xs).sum()/d.sum()
        out.append((xc,y,d.sum()/max(d.max(),1)))
    return out
def trace_h(img,x0,x1,yguess,half=6,thr=150):
    l=lum(img); out=[]; yc=float(yguess)
    for x in range(x0,x1):
        a=int(round(yc-half)); b=int(round(yc+half))+1
        d=np.clip(thr-l[a:b,x],0,None)
        if d.sum()<1: out.append((x,yc,0)); continue
        ys=np.arange(a,b); yc=(d*ys).sum()/d.sum()
        out.append((x,yc,d.sum()/max(d.max(),1)))
    return out
def smooth_pts(pts,k=7):
    P=np.array(pts,np.float64); 
    if len(P)<k: return P
    ker=np.ones(k)/k; out=P.copy()
    for c in range(P.shape[1]):
        pad=np.pad(P[:,c],(k//2,k//2),mode='edge'); out[:,c]=np.convolve(pad,ker,'valid')
    return out
def isband(img): return (img[...,2]>img[...,0]+2)&(lum(img)>140)
def band_rebuild(img,y0,y1,xa,xb,side,k=9,width=None,skin_src=None,trace_half=5,xguess=None,ink_thr=110):
    """Rebuild a vertical-ish rim band next to an outline.
    side: 'left' = band lies left of the line (skin further left); 'right' = band right of line.
    width: None -> keep measured band width, smoothed; or callable y->width (px) measured from line inner edge.
    Returns modified copy."""
    out=img.copy(); l=lum(img); bandm=isband(img)
    rows=list(range(y0,y1))
    # line inner edge per row: first ink pixel scanning from the skin side towards the line
    li=[]; bi=[]; cols=[]
    for y in rows:
        seg=l[y,xa:xb]; ink=np.nonzero(seg<ink_thr)[0]
        if len(ink)==0: li.append(np.nan); bi.append(np.nan); cols.append(None); continue
        if side=='left':
            e=xa+ink.min()  # inner edge (left edge of line)
            # band run: contiguous band pixels left of e
            x=e-1
            while x>xa and (bandm[y,x] or l[y,x]>=ink_thr and l[y,x]<175 and img[y,x,2]>img[y,x,0]-30): x-=1
            li.append(e); bi.append(e-1-x)
            cols.append(img[y,x+1:e].mean(0) if e-1-x>0 else None)
        else:
            e=xa+ink.max()+1
            x=e
            while x<xb-1 and (bandm[y,x] or l[y,x]>=ink_thr and l[y,x]<175 and img[y,x,2]>img[y,x,0]-30): x+=1
            li.append(e); bi.append(x-e)
            cols.append(img[y,e:x].mean(0) if x-e>0 else None)
    li=np.array(li,float); bi=np.array(bi,float)
    ok=~np.isnan(li)
    li=np.interp(np.arange(len(rows)),np.nonzero(ok)[0],li[ok]); bi=np.interp(np.arange(len(rows)),np.nonzero(ok)[0],bi[ok])
    lis=smooth_pts(li[:,None],k)[:,0]
    if width is None: ws=smooth_pts(bi[:,None],k)[:,0]
    else: ws=np.array([width(y) for y in rows],float)
    # typical band colour profile from rows with good band
    good=[c for c in cols if c is not None]
    bcol=np.median(np.array(good),0) if good else np.array([198,208,219.])
    for j,y in enumerate(rows):
        e=lis[j]; w=ws[j]
        if side=='left':
            edge=e-w  # band from edge..e
            xs=np.arange(xa,int(np.ceil(li[j])))
            # skin fill for pixels left of edge that are band/greyish now
            for x in xs:
                cov=np.clip(x+1-edge,0,1)  # fraction of pixel inside band (right of edge)
                if x>=li[j]: continue
                base=out[y,x]
                if cov<1 and (bandm[y,x] or (x>=edge-3)):
                    # skin colour from left of the original band
                    sx=int(min(edge,li[j]-bi[j])-3)
                    base=img[y,max(sx,xa-8)]
                out[y,x]=base*(1-cov)+bcol*cov
        else:
            edge=e+w
            for x in range(int(np.floor(li[j])),xb):
                cov=np.clip(edge-x,0,1)
                if x<li[j]: continue
                base=out[y,x]
                if cov<1 and (bandm[y,x] or (x<=edge+3)):
                    sx=int(max(edge,li[j]+bi[j])+3)
                    base=img[y,min(sx,xb+8)]
                out[y,x]=base*(1-cov)+bcol*cov
    return out
def line_edges(img,y0,y1,xa,xb,side,ink_thr=110):
    l=lum(img); e=[]
    for y in range(y0,y1):
        ink=np.nonzero(l[y,xa:xb]<ink_thr)[0]
        if len(ink)==0: e.append(np.nan); continue
        e.append(xa+ink.min() if side=='left' else xa+ink.max()+1)
    e=np.array(e,float); ok=~np.isnan(e)
    return np.interp(np.arange(len(e)),np.nonzero(ok)[0],e[ok])
def band_extent(img,y0,y1,e,side,maxw=20):
    bandm=isband(img)|((lum(img)>120)&(lum(img)<200)&(sat(img)<45)); o=[]
    for j,y in enumerate(range(y0,y1)):
        ei=int(round(e[j])); n=0
        if side=='left':
            x=ei-1
            while n<maxw and bandm[y,x]: x-=1; n+=1
        else:
            x=ei
            while n<maxw and bandm[y,x]: x+=1; n+=1
        o.append(n)
    return np.array(o,float)
def band_profile(img,y0,y1,xa,xb,side,nbins=10):
    e=line_edges(img,y0,y1,xa,xb,side); w=band_extent(img,y0,y1,e,side)
    prof=[[] for _ in range(nbins)]
    for j,y in enumerate(range(y0,y1)):
        if w[j]<3: continue
        for k in range(int(w[j])):
            x=int(round(e[j]))-1-k if side=='left' else int(round(e[j]))+k
            u=(k+0.5)/w[j]; prof[min(int(u*nbins),nbins-1)].append(img[y,x])
    return np.array([np.median(p,0) if p else [198,208,219] for p in prof],np.float32)
def band_paint(img,y0,y1,xa,xb,side,width,prof,k=7,skin_off=2):
    """repaint band in rows y0..y1 next to line (side as in band_rebuild) with width(y) and colour profile prof"""
    out=img.copy(); e=smooth_pts(line_edges(img,y0,y1,xa,xb,side)[:,None],k)[:,0]
    eraw=line_edges(img,y0,y1,xa,xb,side)
    o=band_extent(img,y0,y1,eraw,side); nb=len(prof)
    for j,y in enumerate(range(y0,y1)):
        w=width(y); ej=e[j]
        if side=='left':
            xs_old=int(round(eraw[j]-o[j]))  # old inner edge
            seg=img[y,max(xa,xs_old-skin_off-5):max(xa,xs_old-skin_off)+1]; seg=seg[~((seg[:,2]>seg[:,0]-30)&(seg.mean(1)>120))] if len(seg) else seg; skin=np.median(seg,0) if len(seg) else img[y,xa]
            for x in range(int(np.floor(ej-max(w,o[j])-3)),int(eraw[j])):
                d=ej-(x+0.5)  # distance from line edge to pixel centre
                base=skin if x>=xs_old-skin_off else img[y,x]
                if d<0: continue
                u=d/max(w,1e-3); cov=np.clip(w-d+0.5,0,1)
                col=prof[min(int(u*nb),nb-1)] if w>0 else base
                out[y,x]=base*(1-cov)+col*cov
        else:
            xs_old=int(round(eraw[j]+o[j]))
            seg=img[y,min(xb,xs_old+skin_off):min(xb,xs_old+skin_off+6)]; seg=seg[~((seg[:,2]>seg[:,0]-30)&(seg.mean(1)>120))] if len(seg) else seg; skin=np.median(seg,0) if len(seg) else img[y,xb]
            for x in range(int(eraw[j]),int(np.ceil(ej+max(w,o[j])+3))):
                d=(x+0.5)-ej
                base=skin if x<=xs_old+skin_off else img[y,x]
                if d<0: continue
                u=d/max(w,1e-3); cov=np.clip(w-d+0.5,0,1)
                col=prof[min(int(u*nb),nb-1)] if w>0 else base
                out[y,x]=base*(1-cov)+col*cov
    return out
def band_paint2(img,y0,y1,xa,xb,side,width,prof,k=7,extra=2,minerase=0):
    out=img.copy(); eraw=line_edges(img,y0,y1,xa,xb,side)
    es=smooth_pts(eraw[:,None],k)[:,0]; o=band_extent(img,y0,y1,eraw,side); nb=len(prof)
    Bm=np.zeros((H,W),bool); ink=lum(img)<110
    for j,y in enumerate(range(y0,y1)):
        e=int(round(eraw[j]))
        ow=max(o[j]+extra,minerase)
        if side=='left': Bm[y,max(xa,int(e-ow)):e]=True
        else: Bm[y,e:min(xb,int(e+ow))]=True
    skin=neighbor_fill(img,Bm,r=2,excl=ink)
    for j,y in enumerate(range(y0,y1)):
        w=width(y); e=int(round(eraw[j]))
        xr=range(xa,e) if side=='left' else range(e,xb)
        for x in xr:
            d=(es[j]-(x+0.5)) if side=='left' else ((x+0.5)-es[j])
            base=skin[y,x]
            if d<0 or w<=0: out[y,x]=base; continue
            cov=np.clip(w-d+0.5,0,1); col=prof[min(int(d/w*nb),nb-1)]
            out[y,x]=base*(1-cov)+col*cov
    return out
def reline_v(img,y0,y1,xguess,width=None,inside='right',k=15,half=5,thr=150,pad=2,taper=(None,None),deg=None):
    """Redraw a near-vertical outline between rows y0..y1 as one smooth even stroke."""
    t=trace_v(img,y0,y1,xguess,half=half,thr=thr)
    xs=np.array([p[0] for p in t]); ws=np.array([p[2] for p in t]); ys=np.arange(y0,y1)
    if deg is not None:
        cf=np.polyfit(ys,xs,deg); xsm=np.polyval(cf,ys)
    else:
        xsm=smooth_pts(xs[:,None],k)[:,0]
        # pin the ends to the original
        n=len(xs); r=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/6.0,0,1); xsm=xs*(1-r)+xsm*r
    wd=float(np.median(ws[ws>0])) if width is None else width
    out=img.copy(); l=lum(img)
    E=np.zeros((H,W),bool); outside=np.zeros((H,W),bool)
    for j,y in enumerate(ys):
        xc=int(round(xs[j]))
        if l[y,xc]>=110:
            cand=[x for x in range(xc-3,xc+4) if l[y,x]<110]
            if not cand: continue
            xc=min(cand,key=lambda x:abs(x-xs[j]))
        lo=xc; hi=xc+1
        while l[y,lo-1]<110 and xc-lo<8: lo-=1
        while l[y,hi]<110 and hi-xc<8: hi+=1
        lo-=pad; hi+=pad
        for x in range(lo,hi):
            isout=(x+0.5<xsm[j])==(inside=='right')
            if isout: E[y,x]=True; outside[y,x]=True
            elif l[y,x]<150: E[y,x]=True
    # outside -> background; inside -> fill from inside neighbours
    bgfill=E&outside
    out[bgfill]=BG
    ins=E&~outside
    out=neighbor_fill(out,ins,r=2,excl=bgfill|(l<thr))
    pts=[(xsm[j],ys[j]) for j in range(0,len(ys),5)]
    if pts[-1][1]!=ys[-1]: pts.append((xsm[-1],ys[-1]))
    wl=[wd]*len(pts)
    if taper[0] is not None: wl[0]=taper[0]
    if taper[1] is not None: wl[-1]=taper[1]
    cov=stroke_cov(pts,wl)
    paint(out,cov,INK,'over')
    return out,(xs,xsm,wd)
def band_edge_smooth(img,y0,y1,xa,xb,band_side,k=11,target=None,reach=4,bsamp=3,ssamp=3,isb=None,soft=1.0,fitdeg=None,fitexcl=None):
    """Smooth the band/skin boundary. band_side='left': band is left of the boundary, skin right.
    target: optional callable y->boundary x (overrides smoothing).  Leaves the outline untouched."""
    out=img.copy(); bm=isband(img) if isb is None else isb
    xs=[]
    for y in range(y0,y1):
        row=bm[y,xa:xb]
        idx=np.nonzero(row)[0]
        if len(idx)==0: xs.append(np.nan); continue
        xs.append(xa+idx.max()+1 if band_side=='left' else xa+idx.min())
    xs=np.array(xs,float); ok=~np.isnan(xs)
    xs=np.interp(np.arange(len(xs)),np.nonzero(ok)[0],xs[ok])
    if target is not None: xsm=np.array([target(y) for y in range(y0,y1)],float)
    elif fitdeg is not None:
        yy=np.arange(y0,y1); sel=np.ones(len(yy),bool)
        if fitexcl: 
            for (a,b_) in fitexcl: sel&=~((yy>=a)&(yy<b_))
        cf=np.polyfit(yy[sel],xs[sel],fitdeg); xsm=np.polyval(cf,yy)
        n=len(yy); r=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/5.0,0,1); xsm=xs*(1-r)+xsm*r
    else: xsm=smooth_pts(xs[:,None],k)[:,0]
    for j,y in enumerate(range(y0,y1)):
        b=xsm[j]; bo=xs[j]
        if band_side=='left':
            bc=img[y,int(min(b,bo))-bsamp]; 
            sc=img[y,min(W-1,int(max(b,bo))+ssamp)]
            for x in range(int(min(b,bo))-reach,int(max(b,bo))+reach+1):
                cov=np.clip((b-(x+0.5))/soft+0.5,0,1)
                out[y,x]=sc*(1-cov)+bc*cov
        else:
            bc=img[y,int(max(b,bo))+bsamp]
            sc=img[y,max(0,int(min(b,bo))-ssamp-1)]
            for x in range(int(min(b,bo))-reach,int(max(b,bo))+reach+1):
                cov=np.clip(((x+0.5)-b)/soft+0.5,0,1)
                out[y,x]=sc*(1-cov)+bc*cov
    return out,xs,xsm
def smooth_field(img,m,sigma):
    w=cv2.GaussianBlur(m.astype(np.float32),(0,0),sigma)
    num=cv2.GaussianBlur(img*m[...,None].astype(np.float32),(0,0),sigma)
    return num/np.maximum(w,1e-6)[...,None], w
def boundary_x(maskb,y0,y1,xa,xb,band_side):
    xs=[]
    for y in range(y0,y1):
        idx=np.nonzero(maskb[y,xa:xb])[0]
        if len(idx)==0: xs.append(np.nan); continue
        xs.append(xa+idx.max()+1 if band_side=='left' else xa+idx.min())
    xs=np.array(xs,float); ok=~np.isnan(xs)
    return np.interp(np.arange(len(xs)),np.nonzero(ok)[0],xs[ok])
def repaint_band_edge(img,y0,y1,xa,xb,band_side,bnd,strip=5,soft=1.5,sigma=5,protect=None):
    """bnd: array of target boundary x per row (len y1-y0). Repaints a strip of +-strip px around old/new boundary
    with smooth band/skin fields. protect: mask of pixels not to touch (e.g. outline + cyan sliver)."""
    out=img.copy(); bm=isband(img); l=lum(img)
    reg=box(xa,y0-12,xb,y1+12)
    skinm=reg&~bm&(l>100)&(sat(img)>35)
    bandm=reg&bm
    Bf,_=smooth_field(img,bandm,sigma); Sf,_=smooth_field(img,skinm,sigma)
    old=boundary_x(bm,y0,y1,xa,xb,band_side)
    for j,y in enumerate(range(y0,y1)):
        b=bnd[j]; lo=int(min(b,old[j]))-strip; hi=int(max(b,old[j]))+strip+1
        for x in range(max(lo,xa),min(hi,xb)):
            if protect is not None and protect[y,x]: continue
            d=(b-(x+0.5)) if band_side=='left' else ((x+0.5)-b)
            cov=np.clip(d/soft+0.5,0,1)
            out[y,x]=Bf[y,x]*cov+Sf[y,x]*(1-cov)
    return out,old
def smooth_band_edge_auto(img,y0,y1,xa,xb,band_side,deg=3,pin=8,strip=4,soft=1.6,sigma=4,excl=None,protect_r=2):
    bm=isband(img); old=boundary_x(bm,y0,y1,xa,xb,band_side)
    yy=np.arange(y0,y1); sel=np.ones(len(yy),bool)
    if excl:
        for a,b in excl: sel&=~((yy>=a)&(yy<b))
    cf=np.polyfit(yy[sel],old[sel],deg); bnd=np.polyval(cf,yy)
    n=len(yy); r=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/float(pin),0,1); bnd=old*(1-r)+bnd*r
    prot=dil(lum(img)<120,protect_r)
    out,_=repaint_band_edge(img,y0,y1,xa,xb,band_side,bnd,strip=strip,soft=soft,sigma=sigma,protect=prot)
    return out,old,bnd
def ink_centre(img,y,xguess,half=7,thr=90):
    """centre of the dark run nearest xguess on row y (None if none)"""
    l=lum(img[y:y+1,max(0,int(xguess)-half):int(xguess)+half+1])[0]
    x0=max(0,int(xguess)-half); idx=np.nonzero(l<thr)[0]
    if not len(idx): return None
    # group runs, choose nearest to guess
    runs=[]; s=idx[0]; p=idx[0]
    for i in idx[1:]:
        if i!=p+1: runs.append((s,p)); s=i
        p=i
    runs.append((s,p))
    best=min(runs,key=lambda r:abs(x0+(r[0]+r[1])/2-xguess))
    seg=np.arange(best[0],best[1]+1); w=np.clip(thr-l[seg],1,None)
    return x0+float((seg*w).sum()/w.sum())+0.5-0.5, (best[1]-best[0]+1)
def bridge_outline(img,pts,ys,side,width=3.0,band=None,clear_out=10,clear_in=7,interior_excl=None,protect=None):
    """Redraw a near-vertical outline along a smooth path through pts (list of (x,y)) for rows ys.
    side: which side of the line is OUTSIDE ('left' or 'right'). band: (profile Nx3, width_fn(y)) painted on the inside."""
    out=img.copy()
    P=np.array(catmull(pts,10)); o=np.argsort(P[:,1]); P=P[o]
    xp=np.interp(np.arange(H),P[:,1],P[:,0])
    y0,y1=ys[0],ys[-1]
    outside=np.zeros((H,W),bool); inside=np.zeros((H,W),bool)
    for y in range(y0,y1+1):
        xc=xp[y]
        for x in range(int(xc)-clear_out-1,int(xc)+clear_out+2):
            d=(x+0.5)-xc
            if side=='left': d=-d          # d>0 -> outside
            if d>width/2-0.6 and d<=clear_out: outside[y,x]=True
            elif d<=width/2-0.6 and d>=-clear_in: inside[y,x]=True
    if protect is not None: outside&=~protect; inside&=~protect
    out[outside]=BG
    l=lum(out)
    cool=(l>140)&(out[...,2]>out[...,0]-35)
    bad=inside&((l<110)|(np.abs(out-BG).max(2)<12)|isband(out)|cool)
    excl=(l<110)|(np.abs(out-BG).max(2)<12)|isband(out)|cool|outside
    if interior_excl is not None: excl|=interior_excl
    out=neighbor_fill(out,bad,r=2,excl=excl)
    if band is not None:
        prof,wfn=band
        for y in range(y0,y1+1):
            w=wfn(y); xc=xp[y]
            if w<=0.05: continue
            e=xc+width/2 if side=='left' else xc-width/2
            for x in range(int(e)-12,int(e)+13):
                d=((x+0.5)-e) if side=='left' else (e-(x+0.5))
                if d<-0.5 or d>w+1: continue
                cov=np.clip(w-d+0.5,0,1)*np.clip(d+1.0,0,1)
                if cov<=0: continue
                col=prof[min(int(max(d,0)/max(w,1e-3)*len(prof)),len(prof)-1)]
                out[y,x]=out[y,x]*(1-cov)+col*cov
    seg=[(xp[y],y) for y in range(y0,y1+1,4)]
    if seg[-1][1]!=y1: seg.append((xp[y1],y1))
    cov=stroke_cov(seg,[width]*len(seg))
    paint(out,cov,INK)
    return out,xp
