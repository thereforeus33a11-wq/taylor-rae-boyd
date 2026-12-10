import sys
from lib import *
F13='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/herleft/'
F14='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/'
V12C='/home/user/kyoko-agent/taylor/herleft_v12.png'
V12B='/home/user/kyoko-agent/taylor/bare_v12/herleft_bare.png'
def bgmask(a, sat_thr=24, lum_thr=150):
    mx=a.max(-1); mn=a.min(-1); L=lum(a)
    cand=((mx-mn)<sat_thr)&(L>lum_thr)
    n,lab=cv2.connectedComponents(cand.astype(np.uint8),connectivity=4)
    border=np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]]))
    return np.isin(lab,[b for b in border if b!=0])
def bgfield(a,bg):
    dfig=cv2.distanceTransform(bg.astype(np.uint8),cv2.DIST_L2,5)
    clean=(bg&(dfig>25)).astype(np.float32)
    num=cv2.GaussianBlur(a*clean[...,None],(0,0),30); den=cv2.GaussianBlur(clean,(0,0),30)[...,None]
    field=num/np.maximum(den,1e-4)
    return np.where(den>1e-3,field,np.array([201,201,201],np.float32))
def newclean(a, speck_area=150, log=True):
    """ink-preserving background clean: light unsaturated pixels connected to the border are repainted with a
    smooth background field. Pixels that are darker than the background (anti-aliased ink edge) are un-mixed
    from the local halo level and re-mixed over the background, so the line keeps its own AA edge.
    Pixels outside that set (all ink, all figure) are never touched."""
    bg=bgmask(a)
    fig=~bg
    n2,lab2,st2,_=cv2.connectedComponentsWithStats(fig.astype(np.uint8),8)
    main=1+np.argmax(st2[1:,4]); specks=np.zeros_like(bg); info=[]
    for i in range(1,n2):
        if i!=main and st2[i,4]<speck_area:
            specks|=(lab2==i); info.append((int(st2[i,0]),int(st2[i,1]),int(st2[i,4])))
    field=bgfield(a,bg|specks)
    L=lum(a); Lf=lum(field)
    out=a.copy()
    # local halo level: max lum among bg pixels in a 5x5 window
    Lbg=np.where(bg,L,0).astype(np.float32)
    W5=cv2.dilate(Lbg,np.ones((5,5),np.uint8))
    W5=np.maximum(W5,Lf)
    # local ink colour: darkest non-bg pixel within 5x5
    Ld=np.where(bg,999,L).astype(np.float32)
    k=5; pad=k//2
    Lp=np.pad(Ld,pad,constant_values=999); ap=np.pad(a,((pad,pad),(pad,pad),(0,0)),mode='edge')
    best=np.full(L.shape,999,np.float32); ink=np.zeros_like(a)+np.array(INK,np.float32)
    for dy in range(k):
        for dx in range(k):
            l=Lp[dy:dy+H,dx:dx+W]; m=l<best
            best=np.where(m,l,best); ink=np.where(m[...,None],ap[dy:dy+H,dx:dx+W],ink)
    inkL=np.minimum(best,120)
    near=cv2.dilate((~bg).astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    aa=bg&(L<Lf-6)&near
    alpha=np.clip((W5-L)/np.maximum(W5-inkL,1),0,1)
    mix=ink*alpha[...,None]+field*(1-alpha[...,None])
    out[bg]=field[bg]
    out[aa]=mix[aa]
    out[specks]=field[specks]
    if log: print('newclean: bg px',int(bg.sum()),'aa px',int(aa.sum()),'specks',info[:10])
    return out,bg|specks
def harmonic_fill(img, region, valid, iters=400, init_sigma=6.0, pad=24):
    """smooth (Laplace) fill of `region` from the `valid` pixels around it; pixels in neither set are ignored
    (no-flux), so ink lines and background do not bleed in."""
    ys,xs=np.nonzero(region)
    if not len(ys): return img
    y0=max(ys.min()-pad,0); y1=min(ys.max()+pad+1,img.shape[0]); x0=max(xs.min()-pad,0); x1=min(xs.max()+pad+1,img.shape[1])
    u=img[y0:y1,x0:x1].astype(np.float32).copy(); R=region[y0:y1,x0:x1]; V=valid[y0:y1,x0:x1]&~R
    w=(R|V).astype(np.float32)
    c=V.astype(np.float32)
    num=cv2.GaussianBlur(u*c[...,None],(0,0),init_sigma); den=cv2.GaussianBlur(c,(0,0),init_sigma)[...,None]
    init=np.where(den>1e-3,num/np.maximum(den,1e-4),u); u[R]=init[R]
    k=np.array([[0,1,0],[1,0,1],[0,1,0]],np.float32)
    dw=cv2.filter2D(w,-1,k,borderType=cv2.BORDER_CONSTANT)[...,None]
    for it in range(iters):
        nu=cv2.filter2D(u*w[...,None],-1,k,borderType=cv2.BORDER_CONSTANT)/np.maximum(dw,1e-4)
        nu=np.where(dw>0.5,nu,u)
        u[R]=nu[R]
    out=img.copy(); out[y0:y1,x0:x1][R]=u[R]
    return out
