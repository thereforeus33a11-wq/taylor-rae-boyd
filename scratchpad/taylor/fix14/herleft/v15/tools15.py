from common import *
from lib import _g1d
from contour import dense
from scipy.spatial import cKDTree
def poly_dist(pts, bx, step=0.25):
    """unsigned distance + arclength param (0..1) + nearest index to the dense polyline through pts, in box bx"""
    P,tt=dense(pts,step)
    x0,y0,x1,y1=bx
    gy,gx=np.mgrid[y0:y1,x0:x1].astype(np.float64)
    q=np.stack([gx.ravel(),gy.ravel()],1)
    d,i=cKDTree(P).query(q)
    D=np.full((H,W),99.0,np.float32); T=np.full((H,W),-1.0,np.float32)
    D[y0:y1,x0:x1]=d.reshape(gy.shape); T[y0:y1,x0:x1]=(tt[i]/tt[-1]).reshape(gy.shape)
    return D,T,P,tt
def draw_stroke(img, pts, hw_fn, col_fn, alpha_fn=None, bx=None, step=0.25):
    """AA stroke along the curve; hw_fn(t), col_fn(t)->rgb, alpha_fn(t) in 0..1, t = arclength fraction."""
    P,tt=dense(pts,step)
    if bx is None:
        bx=(int(P[:,0].min()-6),int(P[:,1].min()-6),int(P[:,0].max()+7),int(P[:,1].max()+7))
    x0,y0,x1,y1=bx
    gy,gx=np.mgrid[y0:y1,x0:x1].astype(np.float64)
    q=np.stack([gx.ravel(),gy.ravel()],1)
    d,i=cKDTree(P).query(q)
    t=tt[i]/tt[-1]
    hw=np.vectorize(hw_fn)(t); al=np.vectorize(alpha_fn)(t) if alpha_fn else 1.0
    # ends: beyond the end points the nearest point is the end -> distance grows naturally (round caps)
    a=np.clip(hw+0.5-d,0,1)*al
    cols=np.array([col_fn(v) for v in np.linspace(0,1,101)],np.float32)
    C=cols[np.clip((t*100).round().astype(int),0,100)]
    out=img.copy()
    sub=out[y0:y1,x0:x1].reshape(-1,3)
    sub=sub*(1-a[:,None])+C*a[:,None]
    out[y0:y1,x0:x1]=sub.reshape(y1-y0,x1-x0,3)
    return out
def tan_curve_from(img, xs, y0, y1, thr=49):
    R,G=img[...,0],img[...,1]
    pts=[]
    for x in xs:
        col=(R-G)[y0:y1,x]
        idx=np.where((col[:-1]>=thr)&(col[1:]<thr))[0]
        if len(idx): pts.append((x,y0+idx[-1]+0.5+(col[idx[-1]]-thr)/max(col[idx[-1]]-col[idx[-1]+1],1e-3)))
    return np.array(pts)
def split_fill(img, E, tanside, iters=1500):
    """harmonic fill of E, tan side and pale side separately; tanside: float map 0..1 (coverage of tan)"""
    L=lum(img); R,G,B=img[...,0],img[...,1],img[...,2]
    ring=dil(E,3)&~E
    cool=(B>G-4)
    vt=ring&(tanside>0.99)&(L>90)&~cool
    vp=ring&(tanside<0.01)&(L>140)&~cool
    Ft=harmonic_fill(img,E,vt|(~dil(E,3)),iters=iters)
    Fp=harmonic_fill(img,E,vp|(~dil(E,3)),iters=iters)
    out=img.copy()
    a=tanside[...,None]
    mix=Ft*a+Fp*(1-a)
    out[E]=mix[E]
    return out
import garm14 as gm
def refine_centerline(img, pts, search=3.0, sigma=5.0, step=1.0, thr=130):
    P,tt=dense(pts,step)
    L=lum(img)
    tx=np.gradient(P[:,0]); ty=np.gradient(P[:,1]); n=np.hypot(tx,ty); nx,ny=ty/n,-tx/n
    offs=np.arange(-search,search+0.01,0.25)
    out=[]
    for k in range(len(P)):
        xs=P[k,0]+offs*nx[k]; ys=P[k,1]+offs*ny[k]
        v=cv2.remap(L.astype(np.float32),xs.astype(np.float32).reshape(1,-1),ys.astype(np.float32).reshape(1,-1),cv2.INTER_LINEAR)[0]
        w=np.clip(thr-v,0,None)
        o=(offs*w).sum()/w.sum() if w.sum()>0 else 0.0
        out.append(o)
    o=np.array(out)
    o=_g1d(o,sigma/step) if len(o)>8 else o
    Q=np.stack([P[:,0]+o*nx,P[:,1]+o*ny],1)
    return Q
def redraw_line(img, pts, hw, pt_a, rmax=4.0, taper=(4,4), ink=INK, inkdist=70, iters=400):
    """two-sided outline redraw: both sides harmonic-filled from their own side, crisp AA ink on top."""
    P,tt=dense(pts); n=len(P); T=tt/tt[-1]
    x0=int(P[:,0].min()-rmax-8); x1=int(P[:,0].max()+rmax+8); y0=int(P[:,1].min()-rmax-8); y1=int(P[:,1].max()+rmax+8)
    D,I=gm.signed_dist(P[:,0],P[:,1],(x0,y0,x1,y1))
    if D[int(pt_a[1]),int(pt_a[0])]>0: D=-D
    tI=np.where(I>=0,T[np.clip(I,0,n-1)],-1)
    endm=(I<=0)|(I>=n-1)
    zone=(I>=0)&~endm&(np.abs(D)<rmax)
    notink=np.linalg.norm(img-np.array(ink,np.float32),axis=-1)>inkdist
    ring_a=(I>=0)&~endm&(D<=-rmax)&(D>-rmax-3)&notink
    ring_b=(I>=0)&~endm&(D>=rmax)&(D<rmax+3)&notink
    Fa=harmonic_fill(img,zone&(D<0),ring_a,iters=iters)
    Fb=harmonic_fill(img,zone&(D>=0),ring_b,iters=iters)
    out=img.copy()
    out[zone&(D<0)]=Fa[zone&(D<0)]; out[zone&(D>=0)]=Fb[zone&(D>=0)]
    HW=np.vectorize(hw)(tI) if callable(hw) else hw
    a=np.clip(HW+0.5-np.abs(D),0,1)*zone
    out=out*(1-a[...,None])+np.array(ink,np.float32)*a[...,None]
    wt=np.ones(D.shape,np.float32)
    if taper[0]>0: wt*=np.clip(tI*tt[-1]/taper[0],0,1)
    if taper[1]>0: wt*=np.clip((1-tI)*tt[-1]/taper[1],0,1)
    wt=np.where(zone,wt,0)
    return img*(1-wt[...,None])+out*wt[...,None]
def ink_width(img, pts, step=2.0, thr=100):
    """median ink width along a curve (count of pixels darker than thr across the normal)"""
    P,tt=dense(pts,step); L=lum(img)
    tx=np.gradient(P[:,0]); ty=np.gradient(P[:,1]); n=np.hypot(tx,ty); nx,ny=ty/n,-tx/n
    ws=[]
    offs=np.arange(-5,5.01,0.25)
    for k in range(len(P)):
        xs=P[k,0]+offs*nx[k]; ys=P[k,1]+offs*ny[k]
        v=cv2.remap(L.astype(np.float32),xs.astype(np.float32).reshape(1,-1),ys.astype(np.float32).reshape(1,-1),cv2.INTER_LINEAR)[0]
        ws.append((v<thr).sum()*0.25)
    return np.median(ws)
