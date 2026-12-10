import sys; sys.path.insert(0,'tools')
from lib14 import *
def denostril(img):
    L=lum(img); x0,y0,x1,y1=938,334,961,352
    ref=np.median(L[352:358,945:958]); m=np.zeros((H,W),np.uint8)
    dk=(L<95).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(dk,8)
    big=np.isin(lab,[i for i in range(1,n) if st[i,4]>80])
    ol=cv2.dilate(big.astype(np.uint8),np.ones((5,5),np.uint8))
    m[y0:y1,x0:x1]=(L[y0:y1,x0:x1]<ref-6)&(ol[y0:y1,x0:x1]==0)
    m=cv2.dilate(m,np.ones((3,3),np.uint8))&(ol==0).astype(np.uint8)
    out=img.copy()
    # fill from surrounding clean skin by normalised convolution (smooth, no texture)
    clean=((m==0)&(ol==0)).astype(np.float32)
    sl=(slice(y0-14,y1+14),slice(x0-14,x1+14))
    num=cv2.GaussianBlur(img[sl]*clean[sl][...,None],(0,0),3); den=cv2.GaussianBlur(clean[sl],(0,0),3)[...,None]
    ref_im=num/np.maximum(den,1e-4)
    w=np.clip(cv2.GaussianBlur(m[sl].astype(np.float32),(0,0),0.7)*1.6,0,1)[...,None]
    out[sl]=img[sl]*(1-w)+ref_im*w
    return out, m.sum()
C=load('w/s3b_C.png'); B=load('w/s3b_B.png')
C,n1=denostril(C); B,n2=denostril(B); print(n1,n2)
save(C,'w/s3c_C.png'); save(B,'w/s3c_B.png')
