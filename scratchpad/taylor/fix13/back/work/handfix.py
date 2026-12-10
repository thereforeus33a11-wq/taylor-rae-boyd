"""Bare left hand: (1) the arm outline breaks at the wrist (x~462, y 1035-1050) where A's arm line hands over to Q's hand;
(2) the lit edge along the outer side of the hand is broken into cyan/white flecks; give it the same continuous
blue-grey band as the rest of the silhouette."""
from common import *
from strokes import tapered_stroke
from rimfix import nblur, FILL_L, FILL_D, E_INK
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
PTS=[(466.6,1027.0),(465.8,1030.0),(464.7,1032.0),(464.0,1034.0),(463.4,1038.0),(462.9,1042.0),(462.4,1046.0),(462.1,1049.0),(461.8,1052.0),(460.6,1054.0),(459.6,1056.0)]
def left_wrist(I):
    bgi=bgimg(); out=I.copy()
    ys=np.array([p[1] for p in PTS]); xs=np.array([p[0] for p in PTS])
    yy,xx=np.mgrid[0:H,0:W]
    c=np.interp(yy,ys,xs)
    side=(yy>=1033)&(yy<=1051)&(xx>=452)&(xx<c-1.3)
    out[side]=bgi[side]
    st=tapered_stroke(PTS,2.6,2.6,wmid=2.5)
    out=out*(1-st[...,None])+INK*st[...,None]
    return out

def wrist_warp(I,y0=1026,y1=1102,D=30.0):
    """after closing the gap the line still steps ~3 px right at the wrist; pull the hand's outer edge onto the
    v12 bare line (straight there) with a horizontal-only warp that fades out 30 px inward."""
    from shoulderwarp import edge, gs
    V=load('/home/user/kyoko-agent/taylor/bare_v12/back_bare.png')
    ys=np.arange(y0,y1)
    eV=np.array([edge(V,y,'L',420,500) for y in ys]); eB=np.array([edge(I,y,'L',420,500) for y in ys])
    ok=~np.isnan(eV)&~np.isnan(eB)
    eV=np.interp(ys,ys[ok],eV[ok]); eB=np.interp(ys,ys[ok],eB[ok])
    u=np.clip(eB-gs(eV,3.0),-6,6)
    u=gs(u,1.5)*sm(y0+2,y0+10,ys)*(1-sm(y1-14,y1,ys))
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    U=np.zeros((H,W),np.float32)
    for i,y in enumerate(ys):
        x=xx[y]; U[y]=u[i]*np.where(x<=eB[i],1.0,np.clip(1-(x-eB[i])/D,0,1))*(x<560)
    out=cv2.remap(I.astype(np.float32),xx+U,yy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    m=np.abs(U)>0.01; o=I.copy(); o[m]=np.clip(out[m],0,255)
    return o,float(np.abs(u).max())

def hand_band(I,y0=1044,y1=1198,W0=3.2):
    l=I.mean(2); R,G,B_=I[...,0],I[...,1],I[...,2]; rb=R-B_
    bg=bgmask2(I); ink=l<100
    yy,xx=np.mgrid[0:H,0:W]; yf=yy.astype(np.float32)
    strip=np.zeros((H,W),bool); wide=np.zeros((H,W),bool)
    for y in range(y0,y1+4):
        d=np.nonzero(ink[y,395:500])[0]
        if len(d)==0: continue
        xe=395+d.min(); strip[y,xe:xe+11]=True; wide[y,xe:xe+17]=True
    d_in0=cv2.distanceTransform((~ink).astype(np.uint8),cv2.DIST_L2,3)
    skinside=strip&~bg&~ink
    # band width: the forearm's ~4.8 px band narrows to 3.2 px on the hand, and ends at the knuckle
    w=(W0+1.6*(1-sm(1046,1064,yf)))*(1-sm(y1-18,y1,yf))
    # clean the flecks / leftover band pieces beyond the band
    fl=skinside&(d_in0>w+0.5)&(d_in0<=8)&(((B_>R-15))|(l>222)|((l<150)&(rb<60)))
    fl=cv2.dilate(fl.astype(np.uint8),np.ones((3,3),np.uint8))>0
    fl&=skinside&(d_in0>w+0.5)
    ok=(yy>=y0-12)&(yy<=y1+12)&(xx>=395)&(xx<=520)&~bg&~ink&(rb>35)&(l>100)&(d_in0>2.5)&~fl&(B_<R-15)
    f=nblur(I,ok,3.5); den=cv2.GaussianBlur(ok.astype(np.float32),(0,0),3.5)
    fl&=den>0.01
    out=I.copy(); out[fl]=f[fl]
    # the dotted light streak 5-11 px inside the edge (left over from the hand's own lit edge): take the local median
    med=cv2.medianBlur(np.clip(out,0,255).astype(np.uint8),5).astype(np.float32)
    lo=out.mean(2); lm=med.mean(2)
    st2=wide&~bg&~ink&(d_in0>=w+1.0)&(d_in0<=14)&(yy>=1052)&(yy<=y1)&(lo-lm>6)
    st2=(cv2.dilate(st2.astype(np.uint8),np.ones((3,3),np.uint8))>0)&wide&~bg&~ink&(d_in0>=w+1.0)&(yy>=1052)
    out[st2]=med[st2]
    cov=np.clip(w+0.5-d_in0,0,1)*skinside*(yy<y1)
    Sl=nblur(I,ok,5.0).mean(2)
    lit=np.clip((Sl-150)/45,0,1)[...,None]
    FILL=FILL_D*(1-lit)+FILL_L*lit
    T=FILL+(E_INK[None,None,:]-FILL)*np.clip(2.1-d_in0,0,1)[...,None]
    out=out*(1-cov[...,None])+T*cov[...,None]
    return out,int(fl.sum())

def knuckle(I):
    """her-left hand, first knuckle at the outer edge: a brown cluster where the finger crease starts; skin there,
    and the crease starts as a clean tapered line."""
    from strokes import tapered_stroke
    out=I.copy(); l=I.mean(2); rb=I[...,0]-I[...,2]
    yy,xx=np.mgrid[0:H,0:W]
    box=(xx>=407)&(xx<=413)&(yy>=1196)&(yy<=1207)
    # keep the outer outline (left of x 408 and dark) out of the box
    box&=~((xx<=408)&(l<120))
    # keep the crease line below its start
    crease=(l<130)&(yy>=1204)&(xx>=412)
    m=box&~crease
    ok=(xx>=404)&(xx<=430)&(yy>=1186)&(yy<=1222)&~m&(l>190)&(rb>20)
    f=nblur(I,ok,2.2); out[m]=f[m]
    st=tapered_stroke([(411.6,1200.2),(412.4,1202.0),(413.3,1204.0),(414.0,1206.0)],0.6,1.9)
    col=np.array([62,26,12],np.float32)
    out=out*(1-st[...,None])+col*st[...,None]
    return out,int(m.sum())

def repaint_line(I,side,x0,x1,ya,yb,width=2.7,pad=14):
    """inner wrist edges, where the forearm line (A) hands over to the hand line (Q): the line jogs (her right) or
    doubles into a blur (her left). Redraw it along a smooth cubic through the clean line above and below.
    side: which side the background is on ('L' bg left of the line, 'R' bg right)."""
    from strokes import tapered_stroke
    bgi=bgimg(); out=I.copy()
    def cen(y):
        l=I[y,x0:x1].mean(1); w=np.clip(120-l,0,None)
        return (np.arange(x0,x1)*w).sum()/max(w.sum(),1e-3)
    ys=np.r_[np.arange(ya-pad,ya),np.arange(yb+1,yb+1+pad)]
    cs=np.array([cen(y) for y in ys])
    co=np.polyfit(ys,cs,3); c=lambda y: np.polyval(co,y)
    yy,xx=np.mgrid[0:H,0:W]
    cy=c(yy.astype(np.float64))
    rows=(yy>=ya)&(yy<=yb)
    near=rows&(np.abs(xx-cy)<=6)
    bgside=near&((xx<cy-1.3) if side=='L' else (xx>cy+1.3))
    out[bgside]=bgi[bgside]
    l=I.mean(2); sat=I.max(2)-I.min(2); rb=I[...,0]-I[...,2]
    skside=near&((xx>cy+1.3) if side=='L' else (xx<cy-1.3))
    junk=skside&((sat<40)|(l<120))
    ok=(yy>=ya-20)&(yy<=yb+20)&(np.abs(xx-cy)<=16)&((xx>cy+4) if side=='L' else (xx<cy-4))&(rb>40)&(l>110)
    f=nblur(I,ok,2.5); out[junk]=f[junk]
    pts=[(float(c(y)),float(y)) for y in range(ya-6,yb+7,2)]
    st=tapered_stroke(pts,width,width,wmid=width)
    out=out*(1-st[...,None])+INK*st[...,None]
    return out,int(junk.sum())

def right_hand_warp(I,y0=1026,y1=1200,D=42.0):
    """her right hand (from the hand pass) sat 3-8 px inside the v12 bare outline from the wrist to the knuckles;
    pull its outer edge onto the v12 line (horizontal-only warp, fading to zero 42 px inward)."""
    from shoulderwarp import edge, gs
    V=load('/home/user/kyoko-agent/taylor/bare_v12/back_bare.png')
    ys=np.arange(y0,y1)
    eV=np.array([edge(V,y,'R',1150,1300) for y in ys]); eB=np.array([edge(I,y,'R',1150,1300) for y in ys])
    ok=~np.isnan(eV)&~np.isnan(eB)
    eV=np.interp(ys,ys[ok],eV[ok]); eB=np.interp(ys,ys[ok],eB[ok])
    u=np.clip(eB-gs(eV,3.0),-10,10)
    u=gs(u,2.0)*sm(y0+2,y0+14,ys)*(1-sm(y1-18,y1,ys))
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    U=np.zeros((H,W),np.float32)
    for i,y in enumerate(ys):
        x=xx[y]; U[y]=u[i]*np.where(x>=eB[i],1.0,np.clip(1-(eB[i]-x)/D,0,1))*(x>1100)
    out=cv2.remap(I.astype(np.float32),xx+U,yy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    m=np.abs(U)>0.01; o=I.copy(); o[m]=np.clip(out[m],0,255)
    return o,float(np.abs(u).max())
