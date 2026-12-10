from lib14 import *
from lib13 import _g1d
def _curve(ctrl, step=1.0):
    c=catmull([tuple(p) for p in ctrl],n=30); return resample(np.asarray(c,np.float32),step)
def _normals(c):
    t=np.gradient(c,axis=0); t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-6)
    return np.stack([-t[:,1],t[:,0]],1)
def sample(img, pts):
    """bilinear sample img at float pts (N,2) x,y"""
    N=len(pts); Wd=1024; Hd=(N+Wd-1)//Wd; pad=Hd*Wd-N
    P=np.vstack([pts.astype(np.float32),np.zeros((pad,2),np.float32)])
    mx=P[:,0].reshape(Hd,Wd); my=P[:,1].reshape(Hd,Wd)
    r=cv2.remap(img.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return r.reshape(Hd*Wd,-1)[:N] if img.ndim==3 else r.reshape(-1)[:N]
def measure(img, ctrl, R=8, thr=110, step=0.25):
    c=_curve(ctrl); n=_normals(c); L=lum(img)
    ts=np.arange(-R,R+1e-6,step)
    P=c[:,None,:]+n[:,None,:]*ts[None,:,None]
    Lp=sample(L,P.reshape(-1,2)).reshape(len(c),len(ts))
    w=np.clip((thr-Lp)/thr,0,1)
    cen=(w*ts).sum(1)/np.maximum(w.sum(1),1e-3); wid=(Lp<thr*0.75).sum(1)*step
    ok=w.sum(1)>0.5
    return c,n,cen,wid,ok,ts,Lp
def reink(img, ctrl, R=8, thr=110, csig=4.0, wsig=10.0, width=None, wscale=1.0, out='bg', K=6,
          endfade=6, wmin=1.2, wmax=6.0, fixed_offset=None, ink=INK, bg=BGC, verbose=False, return_curve=False,
          inner_pt=None, rimw=3.0, bandw=9.0, RIM=(203,206,214), rimstep=False, outer_pt=None):
    """re-draw a dark outline along ctrl as one smooth tapered stroke. out='bg': the side away from
    the figure (auto-detected) becomes flat background; 'shift': both sides keep their content, shifted
    to abut the new stroke."""
    c,n,cen,wid,ok,ts,Lp=measure(img,ctrl,R,thr)
    idx=np.arange(len(c))
    if (~ok).any() and ok.sum()>2:
        cen[~ok]=np.interp(idx[~ok],idx[ok],cen[ok]); wid[~ok]=np.interp(idx[~ok],idx[ok],wid[ok])
    if fixed_offset is not None: cen[:]=fixed_offset
    cs=_g1d(cen,csig) if csig>0 else cen
    ws=np.clip(_g1d(wid,wsig)*wscale,wmin,wmax) if width is None else (np.interp(np.linspace(0,1,len(c)),np.linspace(0,1,len(np.atleast_1d(width))),np.atleast_1d(width)) if np.ndim(width) else np.full(len(c),float(width)))
    # old inner/outer edges (for shifting content)
    old_lo=cen-wid/2; old_hi=cen+wid/2
    old_lo=_g1d(old_lo,2.0); old_hi=_g1d(old_hi,2.0)
    nc=c+n*cs[:,None]
    nn=_normals(nc)
    # which side is background?
    side=0
    if out=='bg':
        bgl=bgmask(img)
        sp=sample(bgl.astype(np.float32),nc+nn*(R+2)).mean(); sm=sample(bgl.astype(np.float32),nc-nn*(R+2)).mean()
        side=1 if sp>sm else -1
        if outer_pt is not None:
            op=np.array(outer_pt,np.float32); j=((nc-op)**2).sum(1).argmin()
            side=1 if ((op-nc[j])*nn[j]).sum()>0 else -1
        if verbose: print('bg side',side,sp,sm)
    # dense curve
    fine=resample(nc,0.25); fn=_normals(fine)
    fw=np.interp(np.linspace(0,1,len(fine)),np.linspace(0,1,len(nc)),ws)
    fsh_lo=np.interp(np.linspace(0,1,len(fine)),np.linspace(0,1,len(nc)),old_lo-cs)
    fsh_hi=np.interp(np.linspace(0,1,len(fine)),np.linspace(0,1,len(nc)),old_hi-cs)
    fbase=np.interp(np.linspace(0,1,len(fine)),np.linspace(0,1,len(nc)),cs)
    # band pixels
    if inner_pt is not None: K=max(K,int(bandw)+2)
    B=int(R+K+3)
    x0=int(max(0,fine[:,0].min()-B)); x1=int(min(img.shape[1],fine[:,0].max()+B+1))
    y0=int(max(0,fine[:,1].min()-B)); y1=int(min(img.shape[0],fine[:,1].max()+B+1))
    yy,xx=np.mgrid[y0:y1,x0:x1]; Pp=np.stack([xx.ravel(),yy.ravel()],1).astype(np.float32)
    best=np.full(len(Pp),1e9,np.float32); bi=np.zeros(len(Pp),np.int64)
    for s in range(0,len(fine),400):
        f=fine[s:s+400]
        d=((Pp[:,None,:]-f[None,:,:])**2).sum(-1)
        j=d.argmin(1); dj=d[np.arange(len(Pp)),j]
        m=dj<best; best[m]=dj[m]; bi[m]=j[m]+s
    dist=np.sqrt(best)
    sd=((Pp-fine[bi])*fn[bi]).sum(1)   # signed distance along normal
    # only pixels whose nearest point is interior to the curve (not past the ends)
    along=bi/ max(len(fine)-1,1)
    endw=np.clip(np.minimum(bi,len(fine)-1-bi)/(endfade*4),0,1)
    inband=(dist<=B)
    w_half=fw[bi]/2
    img_loc=img[y0:y1,x0:x1].reshape(-1,3).copy()
    new=img_loc.copy()
    # content on each side, shifted so it abuts the new stroke edges
    # side +: original at old_hi + (sd - w/2)
    qp=fine[bi]+fn[bi]*((fsh_hi[bi]+fbase[bi]) - fbase[bi] + (sd-w_half))[:,None]
    qm=fine[bi]+fn[bi]*((fsh_lo[bi]+fbase[bi]) - fbase[bi] + (sd+w_half))[:,None]
    # positions above are relative to the NEW centre; convert: new centre = orig curve + cs; old edge rel. orig = cen+-wid/2
    vp=sample(img,qp); vm=sample(img,qm)
    pos=sd>0
    cont=np.where(pos[:,None],vp,vm)
    if out=='bg':
        outer=(sd*side)>0
        cont[outer]=bg
    if inner_pt is not None:
        # rebuild the inner side: thin rim band then skin sampled beyond the old (too wide) band
        ip=np.array(inner_pt,np.float32); j=((fine-ip)**2).sum(1).argmin()
        isg=1.0 if ((ip-fine[j])*fn[j]).sum()>0 else -1.0
        t=sd*isg-w_half                                # distance inward from the new stroke edge
        q=fine[bi]+fn[bi]*(isg*(w_half+np.maximum(t,bandw)))[:,None]
        skin=sample(img,q)
        if rimstep: k=np.clip(t-rimw+0.5,0,1)
        else: k=np.clip(t/rimw,0,1); k=k*k*(3-2*k)
        reb=np.asarray(RIM,np.float32)*(1-k[:,None])+skin*k[:,None]
        inn=(t>0)
        cont[inn]=reb[inn]
        K=max(K,int(bandw)+2)
    # stroke coverage (AA, 1 px ramp)
    cov=np.clip(w_half+0.5-np.abs(sd),0,1)
    col=cov[:,None]*ink+(1-cov[:,None])*cont
    # weight: full within the band, fade at K px beyond the stroke on content sides, fade at curve ends
    wb=np.clip((w_half+K+1-np.abs(sd)),0,1)
    if inner_pt is not None: wb=np.where(t>0,np.clip(bandw+2-t,0,1),wb)
    if out=='bg': wb=np.where((sd*side)>0, np.clip(w_half+R+2-np.abs(sd),0,1), wb)
    wgt=(wb*endw*inband)[:,None]
    res=img_loc*(1-wgt)+col*wgt
    out_img=img.copy(); out_img[y0:y1,x0:x1]=res.reshape(y1-y0,x1-x0,3)
    if return_curve: return out_img,(nc,ws)
    return out_img
