from restore import *
def resharpen(img, region, up=4, s1=1.6, s2=3.0, Lk_max=70, verbose=False):
    """re-render the outer silhouette edge (ink against flat bg) inside `region` (bool):
    estimate sub-pixel ink coverage from the blurred edge, smooth the contour at 4x, re-AA it.
    Interior pixels more than 2 px inside the silhouette are left untouched."""
    out=img.copy()
    ys,xs=np.nonzero(region)
    if len(ys)==0: return out
    y0=max(0,ys.min()-12); y1=min(img.shape[0],ys.max()+13); x0=max(0,xs.min()-12); x1=min(img.shape[1],xs.max()+13)
    a=img[y0:y1,x0:x1]; R=region[y0:y1,x0:x1]
    bgfull=pockets(img); bg=bgfull[y0:y1,x0:x1]
    L=lum(a)
    dbg=cv2.distanceTransform((~bg).astype(np.uint8),cv2.DIST_L2,5)
    dfig=cv2.distanceTransform(bg.astype(np.uint8),cv2.DIST_L2,5)
    Lk=np.minimum(cv2.erode(L.astype(np.float32),np.ones((7,7),np.uint8)),Lk_max)
    alpha=np.clip((201.0-L)/np.maximum(201.0-Lk,60),0,1)
    c=np.where(bg, alpha*(dfig<=3), 1.0).astype(np.float32)
    ring=(~bg)&(dbg<=2.0)
    c=np.where(ring, np.maximum(alpha,0.0), c)
    c=np.where((~bg)&(dbg>2.0),1.0,c)
    h,w=c.shape
    hi=cv2.resize(c,(w*up,h*up),interpolation=cv2.INTER_LINEAR)
    hi=cv2.GaussianBlur(hi,(0,0),s1)
    B=(hi>0.5).astype(np.float32)
    B=cv2.GaussianBlur(B,(0,0),s2*up/4)
    B=(B>0.5).astype(np.float32)
    cn=cv2.resize(B,(w,h),interpolation=cv2.INTER_AREA)
    # ink colour: local darkest pixels
    Kw=np.clip((90-L)/90,0,1).astype(np.float32)
    num=cv2.blur(a*Kw[...,None],(7,7)); den=cv2.blur(Kw,(7,7))[...,None]
    ink=np.where(den>0.02,num/np.maximum(den,1e-4),INK)
    band=(bg&(dfig<=4))|ring
    new=a.copy()
    # inside-ring: pixels the new contour fully covers become ink-ish only if they were already darkish
    nb=cn[...,None]*ink+(1-cn[...,None])*BGC
    new[band]=nb[band]
    # ring pixels that are not ink-like (e.g. hair fill touching bg) keep their own colour under coverage
    keep=ring&(L>150)
    new[keep]=(cn[...,None]*a+(1-cn[...,None])*BGC)[keep]
    wR=cv2.GaussianBlur(R.astype(np.float32),(0,0),1.0); wR=np.maximum(wR,R)
    out[y0:y1,x0:x1]=a*(1-wR[...,None])+new*wR[...,None]
    return out
