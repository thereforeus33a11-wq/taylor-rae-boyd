from lib14 import *
from lib13 import _g1d
def pockets(a, minarea=120):
    L=lum(a); cand=(sat(a)<10)&(np.abs(L-201)<9)
    n,lab,st,_=cv2.connectedComponentsWithStats(cand.astype(np.uint8),connectivity=4)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])).tolist())
    keep=[i for i in range(1,n) if i in border or st[i,4]>=minarea]
    return np.isin(lab,keep)
def restore_lines(cur, ref, excl=None, Zpx=4, kthr=100, verbose=True, check=True):
    """restore outline pixels next to the background from ref (aligned, crisp), with halos
    unmixed to the flat background. Returns out, applied-weight map, auto-excluded mask."""
    H_,W_=cur.shape[:2]
    bg=pockets(cur)
    dbg=cv2.distanceTransform((~bg).astype(np.uint8),cv2.DIST_L2,5)   # fig pixels: dist to bg
    dfig=cv2.distanceTransform(bg.astype(np.uint8),cv2.DIST_L2,5)     # bg pixels: dist to fig
    Zout=bg&(dfig<=Zpx); Zin=(~bg)&(dbg<=Zpx); Z=Zout|Zin
    Lr=lum(ref); Lc=lum(cur)
    K=(Lr<kthr)
    # outer region of ref: flood from far background through non-ink pixels
    M=((~K)&(Z|bg)).astype(np.uint8)
    n,lab=cv2.connectedComponents(M,connectivity=4)
    seeds=np.unique(lab[bg&(dfig>Zpx+1)]); seeds=seeds[seeds>0]
    O=np.isin(lab,seeds)&Z
    # --- mismatch detection ---
    bad=np.zeros((H_,W_),bool)
    ring=(~bg)&(dbg>3)&(dbg<=9)
    bad|=ring&(np.abs(ref-cur).max(-1)>28)
    Kc=(Lc<85)&Zin
    Kd=cv2.dilate(K.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
    bad|=Kc&~Kd
    bad|=O&(~bg)&(dbg>2.5)&(sat(cur)>45)          # ref says outside, cur has colourful figure
    bad|=O&(sat(ref)>45)&(~bg)                     # leak into colourful interior
    if not check: bad[:]=False
    badd=cv2.dilate(bad.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))).astype(bool)
    ex=badd if excl is None else (badd|excl)
    # --- unmix ---
    dK=cv2.distanceTransform((~K).astype(np.uint8),cv2.DIST_L2,5)
    Lo=np.where(O,Lr,0).astype(np.float32)
    Lh=cv2.dilate(Lo,np.ones((7,7),np.uint8)); Lh=np.maximum(Lh,201)
    Kw=(K*np.clip((kthr-Lr)/kthr,0.05,1)).astype(np.float32)
    num=cv2.blur(ref*Kw[...,None],(5,5)); den=cv2.blur(Kw,(5,5))[...,None]
    ink=np.where(den>1e-4,num/np.maximum(den,1e-4),INK)
    Ld=lum(ink)
    a=np.clip((Lh-Lr)/np.maximum(Lh-Ld,30),0,1)*(dK<=2.5)
    outO=a[...,None]*ink+(1-a[...,None])*BGC
    new=cur.copy()
    new[Zin]=ref[Zin]
    new[O]=outO[O]
    w=Z.astype(np.float32)*(1-ex)
    w=np.minimum(w, 1-cv2.GaussianBlur(ex.astype(np.float32),(0,0),2.0)) * Z
    out=cur*(1-w[...,None])+new*w[...,None]
    if verbose: print('Z',Z.sum(),'O',O.sum(),'bad',bad.sum(),'applied',(w>0.5).sum())
    return out,w,badd,O
