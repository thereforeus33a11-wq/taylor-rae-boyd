"""Remove small stray dark dashes/dots and light-blue flecks inside given boxes (no freckles live there)."""
from common import *
def clean_specks(img,boxes,dbg=False,dark_thr=26,maxa=16):
    out=img.copy(); allm=np.zeros((H,W),bool)
    for (x0,y0,x1,y1) in boxes:
        sub=np.clip(img[y0:y1,x0:x1],0,255).astype(np.uint8); l=sub.mean(2).astype(np.float32)
        med=cv2.medianBlur(np.clip(l,0,255).astype(np.uint8),11).astype(np.float32)
        ink=l<90
        n0,lab0,st0,_=cv2.connectedComponentsWithStats(ink.astype(np.uint8),connectivity=8)
        bigink=np.zeros(n0,bool); bigink[1:]=st0[1:,4]>40; bigink=bigink[lab0]
        bign=cv2.dilate(bigink.astype(np.uint8),np.ones((3,3),np.uint8))>0
        dark=(l<med-dark_thr)
        n,lab,st,_=cv2.connectedComponentsWithStats(dark.astype(np.uint8),connectivity=8)
        m=np.zeros_like(dark)
        for i in range(1,n):
            if st[i,4]<=maxa and max(st[i,2],st[i,3])<=8:
                comp=lab==i
                if (comp&bign).any(): continue
                m|=comp
        R,G,B=sub[...,0].astype(np.float32),sub[...,1].astype(np.float32),sub[...,2].astype(np.float32)
        blue=(B>R+4)&(l>140)
        bg=np.abs(sub.astype(np.float32)-bgimg()[y0:y1,x0:x1]).max(2)<10
        n2,lab2,st2,_=cv2.connectedComponentsWithStats(blue.astype(np.uint8),connectivity=8)
        for i in range(1,n2):
            if st2[i,4]<=20:
                m|=lab2==i
        m=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))>0
        m&=~bigink
        if m.any():
            out[y0:y1,x0:x1]=cv2.inpaint(sub,m.astype(np.uint8),3,cv2.INPAINT_TELEA).astype(np.float32)
        allm[y0:y1,x0:x1]|=m
    if dbg: return out,allm
    return out

def edge_smooth(img,box,d,band=(0.5,7.5),half=4):
    """Median along direction d (dx,dy) for skin pixels within a band inside the outline: removes dashed marks
    running along an edge but keeps the light/dark profile across it."""
    out=img.copy(); x0,y0,x1,y1=box
    sub=img[y0:y1,x0:x1]; l=sub.mean(2)
    ink=(l<90).astype(np.uint8)
    dist=cv2.distanceTransform(1-ink,cv2.DIST_L2,3)
    bgm=np.abs(sub-bgimg()[y0:y1,x0:x1]).max(2)<12
    dbg=cv2.distanceTransform((~bgm).astype(np.uint8),cv2.DIST_L2,3)
    m=(dist>band[0])&(dist<band[1])&~bgm&(dbg>2.5)
    d=np.array(d,np.float32); d/=np.linalg.norm(d)
    yy,xx=np.mgrid[0:y1-y0,0:x1-x0].astype(np.float32)
    samples=[]
    for t in range(-half,half+1):
        samples.append(cv2.remap(sub,xx+d[0]*t,yy+d[1]*t,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
    S=np.stack(samples,0); Ls=S.mean(3)
    idx=np.argsort(Ls,axis=0)[half]
    med=np.take_along_axis(S,idx[None,...,None].repeat(3,3),0)[0]
    w=cv2.GaussianBlur(m.astype(np.float32),(0,0),0.5)*m
    out[y0:y1,x0:x1]=sub*(1-w[...,None])+med*w[...,None]
    return out
