import numpy as np, cv2
from PIL import Image, ImageDraw
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/herright/'
CLOTHED='/home/user/kyoko-agent/taylor/herright_v12.png'
BARE12='/home/user/kyoko-agent/taylor/bare_v12/herright_bare.png'
H,W=2496,1664
def load(p): return np.array(Image.open(p).convert('RGB')).astype(np.float32)
def save(a,p): Image.fromarray(np.clip(a+0.5,0,255).astype(np.uint8)).save(p)
def mask(name): return np.array(Image.open(D+'m/'+name+'.png')).astype(np.float32)/255.
def lum(a): return a[...,0]*0.299+a[...,1]*0.587+a[...,2]*0.114
def skinness(a):
    R,G,B=a[...,0],a[...,1],a[...,2]
    gr=G/np.maximum(R,1)
    warm=np.clip((R-B-25)/25,0,1)
    notdark=np.clip((lum(a)-55)/50,0,1)
    nothair=np.clip((R-G-38)/12,0,1)
    return warm*notdark*nothair
# tan -> pale affine map (spec 7-USER / 8b anchors)
PA=np.array([0.725,0.761,0.79],np.float32); PB=np.array([77.7,83.7,68.9],np.float32)
def pale_of(t): return t*PA+PB
def feather(m,s):
    return cv2.GaussianBlur(m.astype(np.float32),(0,0),s) if s>0 else m.astype(np.float32)
def blend(a,b,w):
    w=w[...,None] if w.ndim==2 else w
    return a*(1-w)+b*w

# ---------- geometry / drawing ----------
def catmull(pts, n=20):
    P=np.array(pts,np.float32)
    if len(P)<3:
        t=np.linspace(0,1,n*(len(P)-1)+1)[:,None]; return P[0]*(1-t)+P[-1]*t
    P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]])
    out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        for t in np.linspace(0,1,n,endpoint=False):
            t2,t3=t*t,t*t*t
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t2+(-p0+3*p1-3*p2+p3)*t3))
    out.append(P[-2]); return np.array(out)
def resample(c, step=0.5):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
    s=np.arange(0,d[-1],step); return np.c_[np.interp(s,d,c[:,0]),np.interp(s,d,c[:,1])]
def stroke(curve, widths, shape=(2496,1664), ss=4):
    """anti-aliased stroke mask; widths scalar or array per point (px)"""
    c=resample(np.asarray(curve,np.float32),0.35)
    w=np.broadcast_to(np.asarray(widths,np.float32),(len(curve),)) if np.ndim(widths)==0 else np.interp(np.linspace(0,1,len(c)),np.linspace(0,1,len(widths)),widths)
    if np.ndim(widths)==0: w=np.full(len(c),float(widths))
    x0=int(max(0,np.floor(c[:,0].min()-w.max()-3))); y0=int(max(0,np.floor(c[:,1].min()-w.max()-3)))
    x1=int(min(shape[1],np.ceil(c[:,0].max()+w.max()+3))); y1=int(min(shape[0],np.ceil(c[:,1].max()+w.max()+3)))
    im=Image.new('L',((x1-x0)*ss,(y1-y0)*ss),0); d=ImageDraw.Draw(im)
    for (x,y),r in zip(c,w/2):
        if r<=0.02: continue
        X=(x-x0)*ss; Y=(y-y0)*ss; R=r*ss; d.ellipse([X-R,Y-R,X+R,Y+R],fill=255)
    a=np.array(im.resize((x1-x0,y1-y0),Image.BOX)).astype(np.float32)/255.
    m=np.zeros(shape,np.float32); m[y0:y1,x0:x1]=a; return m
def poly(pts, shape=(2496,1664), ss=4):
    P=np.asarray(pts,np.float32)
    x0=int(max(0,np.floor(P[:,0].min()-2))); y0=int(max(0,np.floor(P[:,1].min()-2)))
    x1=int(min(shape[1],np.ceil(P[:,0].max()+2))); y1=int(min(shape[0],np.ceil(P[:,1].max()+2)))
    im=Image.new('L',((x1-x0)*ss,(y1-y0)*ss),0)
    ImageDraw.Draw(im).polygon([((x-x0)*ss,(y-y0)*ss) for x,y in P],fill=255)
    a=np.array(im.resize((x1-x0,y1-y0),Image.BOX)).astype(np.float32)/255.
    m=np.zeros(shape,np.float32); m[y0:y1,x0:x1]=a; return m
def line_center(img, y0, y1, xlo, xhi, thr=90):
    """per row, centroid of dark pixels between xlo..xhi (callables or ints)"""
    L=lum(img); pts=[]
    for y in range(y0,y1):
        a=int(xlo(y)) if callable(xlo) else xlo; b=int(xhi(y)) if callable(xhi) else xhi
        row=L[y,a:b]; w=np.clip((thr-row)/thr,0,1)
        if w.sum()>0.8: pts.append((a+(w*np.arange(len(row))).sum()/w.sum(), y, w.sum()))
    return np.array(pts)
def _g1d(v,s):
    r=int(3*s)+1; k=np.exp(-0.5*(np.arange(-r,r+1)/s)**2); k/=k.sum()
    vp=np.r_[np.full(r,v[0]),v,np.full(r,v[-1])]; return np.convolve(vp,k,'valid')
def smooth_curve(pts, s=6):
    p=np.asarray(pts,np.float32); return np.c_[_g1d(p[:,0],s),_g1d(p[:,1],s)]
INK=np.array([20,11,14],np.float32)

def despeckle(img, region, thr=14, maxarea=14, k=9):
    """remove small dark specks (darker than local median by thr) inside region (bool)"""
    L=lum(img).astype(np.float32)
    med=cv2.medianBlur(np.clip(img,0,255).astype(np.uint8),k).astype(np.float32)
    Lm=lum(med)
    cand=((Lm-L)>thr)&region
    n,lab,st,_=cv2.connectedComponentsWithStats(cand.astype(np.uint8),8)
    small=np.zeros_like(cand)
    for i in range(1,n):
        if st[i,4]<=maxarea and max(st[i,2],st[i,3])<=6: small|=(lab==i)
    sm=cv2.dilate(small.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&region
    out=img.copy(); w=cv2.GaussianBlur(sm.astype(np.float32),(0,0),0.6)[...,None]
    out=out*(1-w)+med*w
    return out, small.sum()

def undouble(img, y0, y1, xlo, xhi, gap=14, rimw=4.0, thr=95, RIM=(200,192,198), log=False):
    """remove a second (inner) dark line running just inside an outer outline, row-wise.
    Outer = first dark run from the left in [xlo,xhi); inner = next run starting within `gap` px."""
    out=img.copy(); RIM=np.array(RIM,np.float32); L=lum(img)
    for y in range(y0,y1):
        row=L[y,xlo:xhi]; xs=np.nonzero(row<thr)[0]
        if len(xs)==0: continue
        runs=np.split(xs,np.nonzero(np.diff(xs)>1)[0]+1)
        if len(runs)<2: continue
        o,i=runs[0],runs[1]
        if i[0]-o[-1]>gap: continue
        oe=xlo+o[-1]; ie=xlo+i[-1]
        seg=img[y,ie+1:ie+16]; sk=skinness(seg[None])[0]
        j=np.nonzero(sk>0.7)[0]
        if len(j)==0: continue
        j0=j[0]; skin=seg[j0:j0+4].mean(0)
        for x in range(oe+1,ie+1+j0):
            t=np.clip((x-oe-0.5)/rimw,0,1)
            out[y,x]=RIM*(1-t)+skin*t
        if log: print(y,oe,ie)
    return out

def smooth_residue(img, region, sigma=4.0, light_thr=12, keep_rim_from=None):
    """inside region: replace pixels that are lighter/greyer than local clean skin (or not skin) with
    a normalized blur of clean skin pixels. Dark line pixels (lum<90) are kept."""
    out=img.copy(); L=lum(img); sk=skinness(img)
    clean=((sk>0.85)&(L>90)).astype(np.float32)
    num=cv2.GaussianBlur(img*clean[...,None],(0,0),sigma); den=cv2.GaussianBlur(clean,(0,0),sigma)[...,None]
    ref=num/np.maximum(den,1e-4)
    bad=region&(L>=90)&((sk<0.85)|(L>lum(ref)+light_thr))
    if keep_rim_from is not None: bad&=~keep_rim_from
    w=cv2.GaussianBlur(bad.astype(np.float32),(0,0),0.6)*region*(L>=80)
    return out*(1-w[...,None])+ref*w[...,None], bad.sum()

def outer_center(img, y0, y1, xlo, xhi, thr=95):
    """per row: centroid of the FIRST dark run (from the left) in xlo..xhi"""
    L=lum(img); pts=[]
    for y in range(y0,y1):
        row=L[y,xlo:xhi]; xs=np.nonzero(row<thr)[0]
        if len(xs)==0: continue
        run=np.split(xs,np.nonzero(np.diff(xs)>1)[0]+1)[0]
        a=max(run[0]-1,0); b=min(run[-1]+2,len(row))
        w=np.clip((thr+40-row[a:b])/(thr+40),0,1)
        pts.append((xlo+a+(w*np.arange(b-a)).sum()/w.sum(), y))
    return np.array(pts,np.float32)

def rebuild_edge(img, xs_of_y, y0, y1, width=3.4, rimw=3.5, ref_off=20, ext=14,
                 RIM=(200,192,198), protect=None, taper=3):
    """skin on the RIGHT of the line. xs_of_y: array of line centre x for rows y0..y1-1.
    Rebuild: flat bg left of the line (ext px), inked line, rim gradient, skin filled from a
    smoothed per-row reference sampled ref_off px right of the line."""
    out=img.copy(); n=y1-y0; xs=np.asarray(xs_of_y,np.float32)
    ref=np.array([img[y-1:y+2, int(xs[i]+ref_off):int(xs[i]+ref_off+4)].reshape(-1,3).mean(0) for i,y in enumerate(range(y0,y1))])
    ref=np.stack([_g1d(ref[:,c],2.0) for c in range(3)],1)
    bgc=np.array([np.median(img[y, max(0,int(xs[i]-ext-10)):int(xs[i]-ext)].reshape(-1,3),0) for i,y in enumerate(range(y0,y1))])
    bgc=np.stack([_g1d(bgc[:,c],3.0) for c in range(3)],1)
    new=img.copy(); wmask=np.zeros((H,W),np.float32)
    for i,y in enumerate(range(y0,y1)):
        xc=xs[i]; a=int(np.floor(xc-ext)); b=int(np.ceil(xc+ref_off))
        for x in range(a,b):
            d=x-xc
            if d< -width/2: new[y,x]=bgc[i]
            else:
                t=np.clip((d-width/2)/rimw,0,1); t=t*t*(3-2*t)
                new[y,x]=np.array(RIM)*(1-t)+ref[i]*t
        tw=min(1.0,(i+1)/taper,(n-i)/taper)
        wmask[y,a:b]=tw
    line=stroke(np.stack([xs,np.arange(y0,y1,dtype=np.float32)],1), width)
    new=new*(1-line[...,None])+np.array(INK,np.float32)*line[...,None]
    wm=wmask*np.maximum(1.0, 0)  # rows already tapered
    wm=np.maximum(wm, line*(wmask>0))
    if protect is not None: wm*=(1-protect)
    return out*(1-wm[...,None])+new*wm[...,None]

def apply_freckles(img, P, skin, tan_strength=0.5, line_thr=95):
    """multiply the shared freckle log-ratio field onto skin; full strength on pale skin, ~half on tan;
    kept off outlines (>= ~3 px) and off non-skin."""
    LR=np.load(D+'w/frk_LR.npy').astype(np.float32)
    sk=np.asarray(skin,np.float32); L=lum(img)
    lines=(L<line_thr).astype(np.uint8)
    dist=cv2.distanceTransform(1-lines,cv2.DIST_L2,5)
    gate=np.clip((dist-2.0)/1.5,0,1)*np.clip((sk-0.35)/0.4,0,1)
    st=tan_strength+(1-tan_strength)*np.clip(P,0,1)
    k=(gate*st)[...,None]
    return img*np.exp(LR*k)

def fill_from_surround(img, region, sigma=4.0, exclude=None, feather_px=1.0):
    """replace region with a normalised blur of the clean skin around it"""
    clean=(~region)&(skinness(img)>0.8)&(lum(img)>95)
    if exclude is not None: clean&=~exclude
    c=clean.astype(np.float32)
    num=cv2.GaussianBlur(img*c[...,None],(0,0),sigma); den=cv2.GaussianBlur(c,(0,0),sigma)[...,None]
    ref=num/np.maximum(den,1e-4)
    w=np.clip(cv2.GaussianBlur(region.astype(np.float32),(0,0),feather_px)*1.0,0,1)
    w=np.maximum(w,region.astype(np.float32))
    return img*(1-w[...,None])+ref*w[...,None]

def rebuild_edge_h(img, pts, x0, x1, width=3.0, rimw=2.5, ext=10, maxfill=12,
                   RIM=(200,192,198), BG=None, taper=3):
    """horizontal-ish outline with skin BELOW it. pts: control points (x,y) of the line centre.
    Per column: background above the line (ext px), inked line, rim gradient, then skin filled down to the
    first clean skin pixel (normalised to a smoothed reference)."""
    out=img.copy(); P=np.array(pts,np.float32)
    c=catmull([tuple(p) for p in P],n=24); c=resample(np.asarray(c,np.float32),0.25)
    xs=np.arange(x0,x1); yc=np.interp(xs,c[:,0],c[:,1])
    L=lum(img); sk=skinness(img)
    ref=[]
    for i,x in enumerate(xs):
        y=int(round(yc[i]+width/2+rimw))
        # first clean skin below
        k=y
        while k<y+maxfill and not (sk[k,x]>0.8 and L[k,x]>95): k+=1
        ref.append(img[k:k+3,x].mean(0))
    ref=np.array(ref); ref=np.stack([_g1d(ref[:,ch],2.0) for ch in range(3)],1)
    bgc=np.array([np.median(img[int(yc[i]-ext-8):int(yc[i]-ext),x].reshape(-1,3),0) if BG is None else BG for i,x in enumerate(xs)])
    bgc=np.stack([_g1d(bgc[:,ch],3.0) for ch in range(3)],1)
    new=img.copy(); wm=np.zeros((H,W),np.float32)
    n=len(xs)
    for i,x in enumerate(xs):
        ya=int(np.floor(yc[i]-ext)); y=int(round(yc[i]+width/2+rimw))
        k=y
        while k<y+maxfill and not (sk[k,x]>0.8 and L[k,x]>95): k+=1
        for yy_ in range(ya,k+1):
            d=yy_-yc[i]
            if d< -width/2: new[yy_,x]=bgc[i]
            else:
                t=np.clip((d-width/2)/rimw,0,1); t=t*t*(3-2*t)
                new[yy_,x]=np.array(RIM)*(1-t)+ref[i]*t
        tw=min(1.0,(i+1)/taper,(n-i)/taper)
        wm[ya:k+1,x]=tw
    line=stroke(np.stack([xs.astype(np.float32),yc.astype(np.float32)],1),width)
    new=new*(1-line[...,None])+np.array(INK,np.float32)*line[...,None]
    wm=np.maximum(wm,line*(wm>0))
    return out*(1-wm[...,None])+new*wm[...,None]

def bg_clean(img, sat_thr=24, lum_thr=150, speck_area=150, log=False):
    """flatten everything outside the figure: flood the light, unsaturated background (incl. halos and
    fringes outside the ink) from the border, re-fill it with a smooth background field, and drop small
    isolated specks. Returns (out, bgmask, removed_specks)."""
    a=img; mx=a.max(-1); mn=a.min(-1); L=lum(a)
    cand=((mx-mn)<sat_thr)&(L>lum_thr)
    n,lab=cv2.connectedComponents(cand.astype(np.uint8),connectivity=4)
    border=np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]]))
    bg=np.isin(lab,[b for b in border if b!=0])
    fig=~bg
    n2,lab2,st2,_=cv2.connectedComponentsWithStats(fig.astype(np.uint8),8)
    main=1+np.argmax(st2[1:,4])
    specks=np.zeros_like(bg)
    info=[]
    for i in range(1,n2):
        if i==main: continue
        if st2[i,4]<speck_area:
            m=lab2==i; specks|=m; info.append((int(st2[i,0]),int(st2[i,1]),int(st2[i,4])))
    bgall=bg|specks
    far=cv2.distanceTransform((~bgall).astype(np.uint8)^1,cv2.DIST_L2,5)  # distance inside bg to figure
    dfig=cv2.distanceTransform(bgall.astype(np.uint8),cv2.DIST_L2,5)
    clean=(bgall&(dfig>25)).astype(np.float32)
    num=cv2.GaussianBlur(a*clean[...,None],(0,0),30); den=cv2.GaussianBlur(clean,(0,0),30)[...,None]
    field=num/np.maximum(den,1e-4)
    field=np.where(den>1e-3,field,np.array([201,201,201],np.float32))
    out=a.copy(); out[bgall]=field[bgall]
    # re-antialias the new outer edge of the ink (the halo removal leaves it stair-stepped)
    k=np.ones((3,3),np.uint8)
    edge=(cv2.dilate(bgall.astype(np.uint8),k)>0)&(cv2.erode(bgall.astype(np.uint8),k)==0)
    bl=cv2.GaussianBlur(out,(0,0),0.75)
    out[edge]=bl[edge]
    return out,bgall,info
