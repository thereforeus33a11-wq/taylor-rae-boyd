import numpy as np, cv2, sys
INK=np.array((14,10,10),np.float32)
def nc_fill(img, valid, scales=(1,2,3,5,8,12)):
    out=img.copy(); v=valid.astype(np.float32); filled=valid.copy()
    for s in scales:
        n=cv2.GaussianBlur(out*v[...,None],(0,0),s); d=cv2.GaussianBlur(v,(0,0),s)
        est=n/np.maximum(d,1e-6)[...,None]; take=(~filled)&(d>0.05)
        out[take]=est[take]; filled|=take; v=filled.astype(np.float32)
    return out
def inkness(img):
    mx=img.max(-1); return np.clip((100-mx)/60.0,0,1)
def finish(fg, alpha, width=4.3, erase=5.0, ss=4, sharpen=True):
    H,W=alpha.shape
    ys,xs=np.nonzero(alpha>0.01); x0,x1=xs.min()-12,xs.max()+12; y0,y1=ys.min()-12,ys.max()+12
    a=alpha[y0:y1,x0:x1]; f=fg[y0:y1,x0:x1].copy()
    m=(a>0.5).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    n,lab,st,_=cv2.connectedComponentsWithStats(m)
    keepc=np.zeros(n,bool); keepc[1+np.argmax(st[1:,4])]=True
    m=keepc[lab].astype(np.float32)
    mb=cv2.resize(m,None,fx=ss,fy=ss,interpolation=cv2.INTER_LINEAR)
    mb=cv2.GaussianBlur(mb,(0,0),1.3*ss)
    hard=(mb>0.5).astype(np.uint8)
    din=cv2.distanceTransform(hard,cv2.DIST_L2,5)/ss
    def down(v): return cv2.resize(v,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA)
    cov=down(hard.astype(np.float32))
    inkc=down(((din>0)&(din<width)).astype(np.float32))
    dpx=down(din)
    ik=inkness(f)
    # 1. erase old outline near the edge
    nonink=(ik<0.02)&(dpx>1.0)&(cov>0.99)
    fill=nc_fill(f,nonink)
    er=(dpx<erase)&(ik>0.02)
    f2=f.copy(); f2[er]=fill[er]
    # 1b. glove rim light (pink/violet) -> glove colour
    R_,G_,B_=f2[...,0],f2[...,1],f2[...,2]
    rimg=(R_>110)&(B_>G_+22)&(B_>75)&(R_-G_>40)&(cov>0.5)
    if rimg.any():
        okg=(R_>90)&(R_-G_>55)&~rimg&(ik<0.02)
        fg_=nc_fill(f2,okg); f2[rimg]=fg_[rimg]
    # 2. denoise flat fills
    f8=np.clip(f2,0,255).astype(np.uint8)
    fb=cv2.bilateralFilter(f8,7,16,2.5).astype(np.float32)
    keep=ik>0.02
    fb[keep]=f2[keep]
    # 3. crisp interior lines
    if sharpen:
        fill2=nc_fill(fb,(ik<0.02))
        Lf=fill2.mean(-1); Lp=fb.mean(-1)
        c=np.clip((Lf-Lp)/np.maximum(Lf-12,1),0,1)*(ik>0.02)
        c2=np.clip((c-0.12)/(0.7-0.12),0,1); c2=c2*c2*(3-2*c2)
        fb=np.where((ik>0.02)[...,None], fill2*(1-c2[...,None])+INK*c2[...,None], fb)
    col=fb*(1-inkc[...,None])+INK*inkc[...,None]
    out_fg=fg.copy(); out_a=alpha.copy()
    out_fg[y0:y1,x0:x1]=col; out_a[y0:y1,x0:x1]=cov
    return out_fg,out_a
