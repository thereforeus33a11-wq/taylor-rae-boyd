"""near-vertical outline with the background on its LEFT and the body (rim band) on its right: rows y0..y1 are
re-drawn from a smooth fit of the clean rows around them (outer edge + width); stray ink on the rim side (a spur
left where another line used to branch off) is refilled from the rim band itself"""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
def _edges(L, y, xlo, xhi, thr=100):
    seg=L[y,xlo:xhi]; r=np.nonzero(seg<thr)[0]
    if not len(r): return None
    runs=np.split(r,np.nonzero(np.diff(r)>1)[0]+1); q=runs[0]
    a=xlo+q[0]; b=xlo+q[-1]
    eo=a-1+(L[y,a-1]-thr)/max(L[y,a-1]-L[y,a],1e-3)+0.5
    ei=b+(L[y,b+1]-thr)/max(L[y,b+1]-L[y,b],1e-3)*-1+0.5+1 if L[y,b+1]>thr else b+1.5
    ei=b+0.5+(thr-L[y,b])/max(L[y,b+1]-L[y,b],1e-3)
    return eo,ei
def redraw(c, y0, y1, xlo, xhi, fit=(14,14), deg=2, bg=None, rim_thr=165, xr=10, log=True):
    L=lum(c); tint=c[...,2]-c[...,0]
    fr=[y for y in range(y0-fit[0],y0)]+[y for y in range(y1+1,y1+1+fit[1])]
    E=np.array([_edges(L,y,xlo,xhi) for y in fr],np.float32)
    ko=np.polyfit(fr,E[:,0],deg); wd=float(np.median(E[:,1]-E[:,0]))
    ink=np.median(c[[y for y in fr]][:, :, :].reshape(-1,3)[(L[fr].reshape(-1)<25)],0)
    if bg is None: bg=np.median(c[y0:y1+1,xlo-8:xlo-2].reshape(-1,3),0)
    # 1) refill everything right of the new line that is darker than the rim (spur, old wider line)
    m=np.zeros((H,W),bool); v=np.zeros((H,W),bool)
    for y in range(y0,y1+1):
        eo=np.polyval(ko,y); ei=eo+wd
        for x in range(int(np.floor(ei)),int(ei)+xr):
            if L[y,x]<rim_thr and tint[y,x]>-45: m[y,x]=True
            else: v[y,x]=True
        for x in range(int(ei)+xr,int(ei)+xr+4): v[y,x]=True
    for y in (y0-1,y1+1):
        eo=np.polyval(ko,y)+wd
        for x in range(int(eo)+1,int(eo)+xr): v[y,x]=L[y,x]>=rim_thr
    f=harmonic_fill(c,m,v,iters=400)
    o=c.copy(); o[m]=f[m]
    # 2) the line itself with sub-pixel coverage
    for y in range(y0,y1+1):
        eo=np.polyval(ko,y); ei=eo+wd
        for x in range(int(eo)-3,int(np.ceil(ei))+1):
            cb=float(np.clip(eo-x,0,1)); ci=max(0.0,min(x+1,ei)-max(x,eo)); cr=float(np.clip(x+1-ei,0,1))
            R=o[y,x] if cr>0 else 0
            if x<eo-1: continue
            o[y,x]=bg*cb+ink*ci+R*cr if cr>0 else bg*cb+ink*ci+o[y,x]*0
            if cb+ci+cr<0.999: o[y,x]=o[y,x]/(cb+ci+cr)
    if log: print('vline redraw rows',y0,y1,'width',round(wd,2),'spur/old px',int(m.sum()))
    return o
def sole_redraw(c, x0, x1, guess, hw=1.55, sig=5.0, bgw=3.5, bodyw=3.5, end_taper=6.0, body='above', log=True):
    """near-horizontal bottom contour (body above, background below): ink re-drawn along a smooth centre curve,
    the background below and the band above refilled from beyond (removes lumps, ghost strips and gaps)"""
    import garm14 as gm
    from lib import _g1d
    ys=gm.col_centres(c,guess,x0,x1,thr=45,win=6)
    pad=12; yp=np.concatenate([np.polyval(np.polyfit(np.arange(x0,x0+8),ys[:8],1),np.arange(x0-pad,x0)),ys,
                               np.polyval(np.polyfit(np.arange(x1-8,x1),ys[-8:],1),np.arange(x1,x1+pad))])
    ysm=_g1d(yp,sig)[pad:-pad]
    xe=np.arange(x0-12,x1+12,0.25,dtype=np.float32)
    k0=np.polyfit(np.arange(x0,x0+6),ysm[:6],1); k1=np.polyfit(np.arange(x1-6,x1),ysm[-6:],1)
    ye=np.where(xe<x0,np.polyval(k0,xe),np.where(xe>x1-1,np.polyval(k1,xe),np.interp(xe,np.arange(x0,x1),ysm)))
    bx=(x0-8,int(ysm.min())-14,x1+8,int(ysm.max())+14)
    D,I=gm.signed_dist(xe,ye,bx)          # + = below (background)
    if body=='below': D=-D
    inx=(gm.xx>=x0)&(gm.xx<x1)
    L=lum(c)
    regb=inx&(D>hw-0.8)&(D<hw+bgw); valb=inx&(D>=hw+bgw)&(D<hw+bgw+5)&(L>185)
    regs=inx&(D<-(hw-0.8))&(D>-(hw+bodyw)); vals=inx&(D<=-(hw+bodyw))&(D>-(hw+bodyw+5))&(L>150)
    o=harmonic_fill(c,regb,valb,iters=300); o=harmonic_fill(o,regs,vals,iters=300)
    ia=np.clip(hw+0.5-np.abs(D),0,1)*inx
    o=o*(1-ia[...,None])+INK*ia[...,None]
    w=(inx&(D>-(hw+bodyw+0.5))&(D<hw+bgw+0.5)).astype(np.float32)
    w*=np.clip((gm.xx-x0)/end_taper,0,1)*np.clip((x1-1-gm.xx)/end_taper,0,1)
    if log: print('sole redraw',x0,x1,'max shift',round(float(np.abs(ysm-ys).max()),2))
    return blend(c,o,w)
