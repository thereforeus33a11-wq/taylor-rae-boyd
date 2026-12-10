from common import *
from lib import _g1d
def collar_edge(c, x0=744, x1=918, ylo=440, yhi=545):
    """skin-side edge of the collar trim in the clothed image: per column, the end of the skin run that sits
    directly above the red trim / collar ink (sub-pixel from the AA ramp)"""
    R,G,B=c[...,0],c[...,1],c[...,2]
    sk=(skinness(c)>0.45)&(G/np.maximum(R,1)>0.56)
    red=(R-G>80)&(G<120)
    E=np.full(W,np.nan)
    for x in range(x0,x1):
        col=sk[ylo:yhi,x]; rc=red[ylo:yhi,x]
        r=np.nonzero(rc)[0]
        if not len(r): continue
        ytrim=r[0]   # first red pixel from the top
        s=np.nonzero(col[:ytrim])[0]
        if not len(s): continue
        yl=s[-1]     # last skin pixel above the trim
        if ytrim-yl>6: continue
        # sub-pixel: luminance ramp from skin (yl) down to the ink/red
        Ls=lum(c[ylo+yl:ylo+yl+1,x])[0]; Ln=lum(c[ylo+yl+1:ylo+yl+2,x])[0]
        E[x]=ylo+yl+1.0
    return E
if __name__=='__main__':
    c=load('w/m1_c.png')
    E=collar_edge(c)
    xs=np.arange(744,918); ok=~np.isnan(E[744:918])
    print('valid cols',ok.sum(),'of',len(xs))
    print([(x,E[x]) for x in range(744,918,6)])

def neckline_fix(b, c, Kb1, x0=744, x1=918):
    E=collar_edge(c)
    xs=np.arange(x0,x1); ok=~np.isnan(E[x0:x1])
    from scipy.signal import medfilt
    xv=xs[ok]; ev=E[x0:x1][ok].astype(np.float64)
    em=medfilt(ev,7)
    good=np.abs(ev-em)<2.5
    xv,ev=xv[good],ev[good]
    X=np.arange(W).astype(np.float64)
    Es=np.interp(X,xv,ev)
    # linear extrapolation at both ends from the last 12 points
    for side in (0,1):
        sel=slice(0,12) if side==0 else slice(-12,None)
        k,b0=np.polyfit(xv[sel],ev[sel],1)
        if side==0: m=X<xv[0]
        else: m=X>xv[-1]
        Es[m]=k*X[m]+b0
    Es=_g1d(Es.astype(np.float32),2.0)
    GAIN=1.22
    sk=skinness(Kb1); sm=(sk>0.5).astype(np.float32)
    S=cv2.GaussianBlur(Kb1*sm[...,None],(0,0),14)/np.maximum(cv2.GaussianBlur(sm,(0,0),14),1e-3)[...,None]
    extra=(GAIN-PA)*(Kb1-S)*np.clip((sk-0.5)/0.3,0,1)[...,None]
    P=pale_of(Kb1)+extra
    Nf=np.load(FX+'herleft/w/Nf.npy')
    zone=(xx>=x0)&(xx<x1)&(yy>=np.minimum(Nf,Es)[None,:]-4)&(yy<=np.maximum(Nf,Es)[None,:]+4)
    # only pixels that are skin model pixels now (pre = Kb1 + w*(P-Kb1)) -> solve w, keep lines
    m_new=np.clip(yy+1-Es[None,:],0,1)
    w=m_new*sk
    new=Kb1+w[...,None]*(P-Kb1)
    # where the current image deviates from the tan/pale model (drawn lines added later, background), keep it
    dvec=P-Kb1; n2=np.maximum((dvec**2).sum(2),1e-3)
    t=np.clip(((b-Kb1)*dvec).sum(2)/n2,0,1)
    dev=np.abs(b-(Kb1+t[...,None]*dvec)).max(2)
    keep=dev>3
    out=b.copy(); r=zone&~keep&(sk>0.05)
    out[r]=new[r]
    print('neck px changed',int((np.abs(out-b).max(2)>2).sum()))
    return out,Es
