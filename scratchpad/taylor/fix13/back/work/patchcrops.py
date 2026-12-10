"""Patch clean crop edits into A with class-wise colour matching. A1.png -> A2.png"""
from common import *
from kpatch import class_weights
def feats(c):
    c=c/255.
    r,g,b=c[...,0:1],c[...,1:2],c[...,2:3]
    return np.concatenate([r,g,b,r*r,g*g,b*b,r*g,r*b,g*b,np.ones_like(r)],-1)
def fit(src,dst,m):
    ys,xs=np.where(m)
    if len(ys)<50: return None
    X=feats(src[ys,xs]); Y=dst[ys,xs]
    M,*_=np.linalg.lstsq(X,Y,rcond=1e-6); return M
def cmap(G,A,excl=None):
    wsG,whG=class_weights(G); wsA,whA=class_weights(A)
    good=np.ones(G.shape[:2],bool) if excl is None else ~excl
    ms=(wsG>0.9)&(wsA>0.9)&good; mh=(whG>0.9)&(whA>0.9)&good
    ms=cv2.erode(ms.astype(np.uint8),np.ones((5,5),np.uint8))>0; mh=cv2.erode(mh.astype(np.uint8),np.ones((5,5),np.uint8))>0
    Ms=fit(G,A,ms); Mh=fit(G,A,mh)
    X=feats(G)
    out=G.copy()
    ws=cv2.GaussianBlur(wsG,(0,0),1.0); wh=cv2.GaussianBlur(whG,(0,0),1.0)
    if Ms is not None: out=out*(1-ws[...,None])+(X@Ms)*ws[...,None]
    if Mh is not None:
        # hair: luminance histogram match + A palette lookup
        hG=(whG>0.9)
        RA,GA_,BA=A[...,0],A[...,1],A[...,2]; rbA=RA-BA; ratA=(RA-GA_)/(np.abs(rbA)+1e-3)
        hA=(ratA<0.54)&(rbA>15)&(A.mean(2)>90)
        lG=G.mean(2); lA=A.mean(2)
        qs=np.linspace(0,100,101)
        pG=np.percentile(lG[hG],qs); pA=np.percentile(lA[hA],qs)
        pG=np.maximum.accumulate(pG+np.arange(101)*1e-4)
        lmap=np.interp(lG,pG,pA)
        # A palette: mean rgb per luminance bin
        bins=np.arange(0,257,4); idx=np.clip((lA[hA]//4).astype(int),0,63)
        pal=np.zeros((64,3)); cnt=np.bincount(idx,minlength=64)
        for c in range(3): pal[:,c]=np.bincount(idx,weights=A[...,c][hA],minlength=64)/np.maximum(cnt,1)
        valid=cnt>20; ctr=np.arange(64)*4+2
        palf=np.stack([np.interp(ctr,ctr[valid],pal[valid,c]) for c in range(3)],-1)
        Hc=np.stack([np.interp(lmap,ctr,palf[:,c]) for c in range(3)],-1)
        out=out*(1-wh[...,None])+Hc*wh[...,None]
    # white highlights / other: lightness match via grey offset
    return out
A=load('A1.png'); bgA=bgimg()
out=A.copy()
for nm,src,b,margin,fe in [('head','crop_head_nano-banana-pro-edit__0.png',(560,0,1060,470),14,10),
                     ('tipsL','crop_tipsL_nano-banana-pro-edit__0.png',(560,600,800,900),14,10),
                     ('tipsR','crop_tipsR_nano-banana-pro-edit__1.png',(920,580,1160,880),14,10)]:
    x0,y0,x1,y1=b
    G=load(src); Ac=A[y0:y1,x0:x1]
    from paltx import transfer
    Gc,_=transfer(G,Ac)
    # background of the patch -> A's clean bg
    bg=bgmask(Gc)
    Gc[bg]=bgA[y0:y1,x0:x1][bg]
    m=np.zeros((y1-y0,x1-x0),np.float32); m[margin:-margin,margin:-margin]=1
    # do not feather at canvas-top edge
    if y0==0: m[:margin,margin:-margin]=1
    m=cv2.GaussianBlur(m,(0,0),fe/2)
    if y0==0: m[:margin+5]=np.maximum(m[:margin+5],m[margin+5:margin+6])
    out[y0:y1,x0:x1]=Ac*(1-m[...,None])+Gc*m[...,None]
    np.save(f'patchmask_{nm}.npy',m)
save(out,'A2.png')
