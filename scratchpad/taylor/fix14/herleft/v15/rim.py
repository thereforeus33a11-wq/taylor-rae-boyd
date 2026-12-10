from common import *
from lib import _g1d
def inner_edge(img, ys, xlo, xhi, thr=100, side='right'):
    """sub-pixel x of the ink edge facing the skin; skin is on the left of the contour (side='right' contour)"""
    L=lum(img); out=[]
    for y in ys:
        row=L[y,xlo:xhi]
        r=np.nonzero(row<thr)[0]
        if not len(r): out.append(np.nan); continue
        if side=='right':
            i=r[0]; x=xlo+i
            a,bv=L[y,x-1],L[y,x]
            out.append(x-1+(a-thr)/max(a-bv,1)+0.5)
        else:
            i=r[-1]; x=xlo+i
            a,bv=L[y,x+1],L[y,x]
            out.append(x+1-(a-thr)/max(a-bv,1)+0.5)
    return np.array(out,np.float32)
def rim_rebuild(img, y0, y1, xlo, xhi, refs, dmax=7.0, dfade=2.5, sk=(9,13), smooth=3.0, tanline=None, side='right'):
    """rebuild the rim band inside a contour for rows y0..y1 from the median ratio profile of reference rows.
    refs: dict name->(rows); tanline: y; rows < tanline use refs['pale'] else refs['tan'] (if given)"""
    ys=np.arange(y0,y1)
    e=inner_edge(img,ys,xlo,xhi,side=side)
    ok=~np.isnan(e); e=np.interp(ys,ys[ok],e[ok]); e=_g1d(e,smooth)
    def profile(rows):
        er=inner_edge(img,rows,xlo,xhi,side=side)
        prof=[]
        for y,ee in zip(rows,er):
            if np.isnan(ee): continue
            xs=np.arange(xlo,xhi)
            d=(ee-(xs+0.5)) if side=='right' else ((xs+0.5)-ee)
            m=(d>=sk[0])&(d<sk[1])
            skin=img[y,xs[m]].mean(0)
            ds=np.arange(0,dmax+dfade+1,0.25)
            vals=np.stack([np.interp(ds,d[::-1] if side=='right' else d,(img[y,xs,c]/skin[c])[::-1] if side=='right' else img[y,xs,c]/skin[c]) for c in range(3)],1)
            prof.append(vals)
        return np.median(np.array(prof),0)
    P={k:profile(np.array(v)) for k,v in refs.items()}
    ds=np.arange(0,dmax+dfade+1,0.25)
    out=img.copy()
    for y,ee in zip(ys,e):
        key='tan' if (tanline is None or y>=tanline) else 'pale'
        if key not in P: key=list(P)[0]
        pr=P[key]
        xs=np.arange(xlo,xhi)
        d=(ee-(xs+0.5)) if side=='right' else ((xs+0.5)-ee)
        m=(d>=sk[0])&(d<sk[1]); skin=img[y,xs[m]].mean(0)
        for x,dd in zip(xs,d):
            if dd<-0.5 or dd>dmax+dfade: continue
            if dd<0:   # the edge pixel itself (part ink): keep
                continue
            r=np.array([np.interp(dd,ds,pr[:,c]) for c in range(3)])
            new=skin*r
            f=np.clip((dmax+dfade-dd)/dfade,0,1)
            out[y,x]=out[y,x]*(1-f)+new*f
    return out
