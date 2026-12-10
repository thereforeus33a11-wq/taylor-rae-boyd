import numpy as np, cv2, sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose')
def cls_glove(img):
    R,G,B=img[...,0],img[...,1],img[...,2]; return (R>80)&(R-G>55)&(R-B>25)&(G<110)
def cls_skin(img):
    R,G,B=img[...,0],img[...,1],img[...,2]; return (R>130)&(R-B>40)&(G/np.maximum(R,1)<0.80)&(G>70)&~cls_glove(img)
def lum(img): return img.mean(-1)
def lut_pairs(Gpx, Opx, nb=12):
    """pair colours at equal luminance quantile ranges (by luminance value)."""
    lg=lum(Gpx); lo=lum(Opx); S=[];T=[]
    lo_min,lo_max=np.percentile(lo,[3,97]); lg_min,lg_max=np.percentile(lg,[3,97])
    for t in np.linspace(0,1,nb):
        # map relative luminance position
        vg=lg_min+t*(lg_max-lg_min); vo=lo_min+t*(lo_max-lo_min)
        sg=Gpx[np.abs(lg-vg)<max(3,(lg_max-lg_min)/nb)]; so=Opx[np.abs(lo-vo)<max(3,(lo_max-lo_min)/nb)]
        if len(sg)>20 and len(so)>20: S.append(np.median(sg,0)); T.append(np.median(so,0))
    return S,T
def poly_feats(c):
    c=c/255.0; r,g,b=c[...,0],c[...,1],c[...,2]
    return np.stack([np.ones_like(r),r,g,b,r*r,g*g,b*b,r*g,r*b,g*b],-1)
def fit_color(S,T,lam=1e-3):
    S=np.array(S,float); T=np.array(T,float)
    F=poly_feats(S); A=F.T@F+lam*np.eye(F.shape[1]); return np.linalg.solve(A,F.T@T)
def apply_color(img,Wc):
    return np.clip(poly_feats(img)@Wc,0,255)
def sharpen_lines(img, mask=None, ink=(14,10,10), lo=0.15, hi=0.75, thr=150):
    """crisp up soft ink lines: coverage c from local non-ink fill, re-mapped with a steeper curve."""
    L=lum(img)
    inkm=L<thr
    # local fill colour from non-ink pixels
    v=(~cv2.dilate(inkm.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)).astype(np.float32)
    num=np.zeros_like(img); den=np.zeros(L.shape,np.float32)
    acc=img*v[...,None]; filled=np.zeros(L.shape,bool); fill=img.copy()
    for s in (1.5,3,5,8):
        n=cv2.GaussianBlur(acc,(0,0),s); d=cv2.GaussianBlur(v,(0,0),s)
        est=n/np.maximum(d,1e-6)[...,None]; take=(~filled)&(d>0.08)&~(v>0)
        fill[take]=est[take]; filled|=take
    INK=np.array(ink,np.float32)
    Lf=lum(fill); c=np.clip((Lf-L)/np.maximum(Lf-INK.mean(),1),0,1)
    c2=np.clip((c-lo)/(hi-lo),0,1); c2=c2*c2*(3-2*c2)
    out=fill*(1-c2[...,None])+INK*c2[...,None]
    w=(inkm|(c>0.05)).astype(np.float32)
    if mask is not None: w*=mask
    return img*(1-w[...,None])+out*w[...,None]
