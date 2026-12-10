from lib14 import *
import reink as RK
def segdraw(I, pts, width, outside_pt, inner_off=1.4, clean=2.4, R=6.0, fade=4.0, box_pad=8, inner_keep_light=True,
            verbose=False, both_sides=False):
    """Redraw one outline segment as a single smooth stroke through pts (index coords).
    width: scalar or list along the curve. Outside (the side of outside_pt) becomes background within R px;
    inside, pixels within width/2+clean that are darker than the colour sampled just past the line
    (width/2+inner_off) are replaced by that sample (old doubled/ghost line remnants); then the stroke is drawn
    with anti-aliased coverage. The change fades in/out over `fade` px of arc at both ends."""
    c=np.asarray(catmull([tuple(p) for p in pts],n=16),np.float32); c=resample(c,0.2)
    t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); nrm=np.stack([-t[:,1],t[:,0]],1)
    s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); Ltot=s[-1]
    wv=np.interp(s/Ltot,np.linspace(0,1,len(np.atleast_1d(width))),np.atleast_1d(width).astype(float)) if np.ndim(width) else np.full(len(c),float(width))
    op=np.array(outside_pt,np.float32); j=((c-op)**2).sum(1).argmin(); side=1 if ((op-c[j])*nrm[j]).sum()>0 else -1
    x0=int(c[:,0].min()-box_pad); x1=int(c[:,0].max()+box_pad+1); y0=int(c[:,1].min()-box_pad); y1=int(c[:,1].max()+box_pad+1)
    gy,gx=np.mgrid[y0:y1,x0:x1]; P=np.stack([gx.ravel(),gy.ravel()],1).astype(np.float32)
    best=np.full(len(P),1e9,np.float32); jj=np.zeros(len(P),int)
    for k in range(0,len(c),400):
        d2=((P[:,None,:]-c[None,k:k+400,:])**2).sum(-1); a=d2.argmin(1); da=d2[np.arange(len(P)),a]
        m=da<best; best[m]=da[m]; jj[m]=a[m]+k
    dm=np.sqrt(best); sgn=np.sign(((P-c[jj])*nrm[jj]).sum(1))*side
    def prof(v):
        if isinstance(v,dict): return np.interp(s/Ltot,v['f'],v['v'])
        return np.interp(s/Ltot,np.linspace(0,1,len(np.atleast_1d(v))),np.atleast_1d(v).astype(float))
    cl=prof(clean); io=prof(inner_off)
    ww=wv[jj]; cov=np.clip(ww/2+0.5-dm,0,1); clj=cl[jj]
    O=I[y0:y1,x0:x1].reshape(-1,3).astype(np.float32)
    samp=RK.sample(I,c[jj]-nrm[jj]*side*(ww/2+io[jj])[:,None])
    bgc=np.array(BGC,np.float32)[None,:]
    Lo=lum(O[None])[0]; Ls=lum(samp[None])[0]
    inner_fix=(sgn<0)&(dm<ww/2+clj)&((Lo<Ls-12) if inner_keep_light else True)
    if both_sides:   # no background side: each side keeps its content, darker line remnants replaced from that side
        samp2=RK.sample(I,c[jj]+nrm[jj]*side*(ww/2+io[jj])[:,None]); Ls2=lum(samp2[None])[0]
        out_fix=(sgn>0)&(dm<ww/2+clj)&(Lo<Ls2-12)
        base=np.where(inner_fix[:,None],samp,np.where(out_fix[:,None],samp2,O))
    else:
        base=np.where(((sgn>0)&(dm<R))[:,None],bgc,np.where(inner_fix[:,None],samp,O))
    new=cov[:,None]*INK+(1-cov[:,None])*base
    a=np.clip(np.minimum(s[jj],Ltot-s[jj])/fade,0,1)*((jj>0)&(jj<len(c)-1))*((dm<R)|(cov>0))
    out=a[:,None]*new+(1-a[:,None])*O
    I2=I.copy(); I2[y0:y1,x0:x1]=out.reshape(y1-y0,x1-x0,3)
    if verbose:
        print('side',side,'box',x0,y0,x1,y1,'arc %.1f'%Ltot)
        for q in (verbose if isinstance(verbose,list) else []):
            k=((c-np.array(q,np.float32))**2).sum(1).argmin(); print('  arc fraction at',q,'%.3f'%(s[k]/Ltot))
    return I2
