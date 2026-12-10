"""Warp Q locally so its hair edges around each nape box line up with A's, then the bare nape can take Q (clean neck)
without a seam where A's hair continues above/beside the box."""
from common import *
A=load('A2.png'); Q=load('Qa2.png')
al=clothes_alpha()
out=Q.copy()
for (x0,y0,x1,y1) in [(600,280,780,480),(890,280,1070,480)]:
    a=A[y0:y1,x0:x1].copy(); q=Q[y0:y1,x0:x1]
    c=al[y0:y1,x0:x1]>0.2
    c=cv2.dilate(c.astype(np.uint8),np.ones((7,7),np.uint8))>0
    a[c]=q[c]
    ga=np.clip(cv2.GaussianBlur(a.mean(2),(0,0),1.0),0,255).astype(np.uint8)
    gq=np.clip(cv2.GaussianBlur(q.mean(2),(0,0),1.0),0,255).astype(np.uint8)
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fl=dis.calc(ga,gq,None)
    wgt=(~c).astype(np.float32)
    fl=np.stack([cv2.GaussianBlur(fl[...,i]*wgt,(0,0),5)/np.maximum(cv2.GaussianBlur(wgt,(0,0),5),1e-3) for i in range(2)],-1)
    fl=np.clip(fl,-7,7)
    # fade the warp to zero at the window border
    h,w=a.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    e=np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,h-1-yy)); fade=np.clip(e/20,0,1)
    fl*=fade[...,None]
    print('flow max',np.abs(fl).max(),'mean',np.abs(fl).mean())
    out[y0:y1,x0:x1]=cv2.remap(q,xx+fl[...,0],yy+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
save(out,'Qnape.png')
