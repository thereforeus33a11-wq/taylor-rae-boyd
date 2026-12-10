from common import *
from lib import _g1d
import garm14 as gm
def dense(pts, step=0.25):
    c=catmull(pts, n=24)
    seg=np.linalg.norm(np.diff(c,axis=0),axis=1); s=np.concatenate([[0],np.cumsum(seg)])
    t=np.arange(0,s[-1],step)
    return np.stack([np.interp(t,s,c[:,0]),np.interp(t,s,c[:,1])],1), t
def redraw_contour(img, pts, hw, inside_pt, ref_frac=(0.0,0.25), rmax=9.0, bg=None, skin_valid=None,
                   taper=(6,6), keep_ink_outside=False, ink=INK, rim=True, log=True, return_masks=False, rim_abs=False):
    """Redraw a body outline along a new centreline `pts` (list of (x,y)).
    hw: half-width, scalar or callable of t in [0,1].  inside_pt: a point on the skin side.
    The rim band (ratio profile vs distance from the ink) is measured on the part of the curve with
    t in ref_frac (where the new line coincides with the old) and re-applied along the whole curve.
    Pixels on the background side -> bg colour; on the skin side -> harmonic fill of skin + rim profile."""
    P,tt=dense(pts); n=len(P); T=tt/tt[-1]
    x0=int(P[:,0].min()-rmax-8); x1=int(P[:,0].max()+rmax+8); y0=int(P[:,1].min()-rmax-8); y1=int(P[:,1].max()+rmax+8)
    D,I=gm.signed_dist(P[:,0],P[:,1],(x0,y0,x1,y1))
    # orient: inside negative
    if D[int(inside_pt[1]),int(inside_pt[0])]>0: D=-D
    tI=np.where(I>=0,T[np.clip(I,0,n-1)],-1)
    HW=np.vectorize(hw)(tI) if callable(hw) else np.full(D.shape,hw,np.float32)
    inb=(I>=0)
    # projections onto the end points are "beyond the ends": exclude (keep original there)
    endm=(I<=0)|(I>=n-1)
    zone=inb&~endm&(np.abs(D)<rmax)
    L=lum(img)
    if bg is None:
        sat=img.max(2)-img.min(2)
        bgpx=img[inb&~endm&(D>rmax-2)&(D<rmax+6)&(L>150)&(sat<14)]
        bg=np.median(bgpx,0) if len(bgpx) else np.array([201,201,201],np.float32)
    out=img.copy()
    # skin side fill
    sk_reg=zone&(D<0)
    valid=inb&~endm&(D<=-rmax)&(D>-rmax-6)&(L>110)
    if skin_valid is not None: valid&=skin_valid
    S=harmonic_fill(img,sk_reg,valid,iters=500)
    # rim ratio profile from the reference part (original image)
    din=-D-HW   # distance from the ink inner edge (>0 inside)
    if rim:
        refm=zone&(tI>=ref_frac[0])&(tI<=ref_frac[1])&(din>-0.2)&(din<rmax-HW)
        Sref=S
        ds=np.arange(0,rmax,0.5)
        prof=np.ones((len(ds),3),np.float32)
        for k,dv in enumerate(ds):
            m=refm&(np.abs(din-dv)<0.35)
            if m.sum()>3:
                prof[k]=np.median(img[m]/np.maximum(Sref[m],1),0)
        prof[-3:]=1.0
        R=np.stack([np.interp(np.clip(din,0,rmax),ds,prof[:,c]) for c in range(3)],-1)
        newskin=S*R
        if rim_abs:
            pa=np.zeros((len(ds),3),np.float32); okk=np.zeros(len(ds),bool)
            for k,dv in enumerate(ds):
                m=refm&(np.abs(din-dv)<0.35)
                if m.sum()>3: pa[k]=np.median(img[m],0); okk[k]=True
            for c in range(3): pa[:,c]=np.interp(ds,ds[okk],pa[okk,c])
            RA=np.stack([np.interp(np.clip(din,0,rmax),ds,pa[:,c]) for c in range(3)],-1)
            wf=np.clip((rmax-1.0-din)/2.0,0,1)[...,None]
            newskin=RA*wf+S*(1-wf)
    else:
        newskin=S; prof=None
    out[sk_reg]=newskin[sk_reg]
    bgm=zone&(D>0)
    out[bgm]=bg
    # ink
    a=np.clip(HW+0.5-np.abs(D),0,1)*zone
    out=out*(1-a[...,None])+ink*a[...,None]
    # end tapers: blend weight along t
    wt=np.ones(D.shape,np.float32)
    if taper[0]>0: wt*=np.clip(tI*tt[-1]/taper[0],0,1)
    if taper[1]>0: wt*=np.clip((1-tI)*tt[-1]/taper[1],0,1)
    wt=np.where(zone,wt,0)
    res=img*(1-wt[...,None])+out*wt[...,None]
    if log: print('redraw_contour: len %.1f px, zone %d px, bg %s'%(tt[-1],int(zone.sum()),np.round(bg)))
    if return_masks: return res,dict(D=D,I=I,tI=tI,zone=zone,prof=prof)
    return res
