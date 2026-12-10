import numpy as np, cv2
from PIL import Image
def ld(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def silhouette(a):
    # background: plain light grey; estimate bg colour from corners per row (gradient)
    H,W,_=a.shape
    bg=np.median(np.concatenate([a[:,:40],a[:,-40:]],1),axis=1)  # per-row bg
    d=np.abs(a-bg[:,None,:]).max(2)
    m=(d>14).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m)
    i=1+np.argmax(st[1:,4]); m=(lab==i)
    # fill holes
    ff=m.astype(np.uint8).copy(); h,w=ff.shape
    mask=np.zeros((h+2,w+2),np.uint8); inv=(1-ff).astype(np.uint8)
    cv2.floodFill(inv,mask,(0,0),2)
    m=m|(inv==1)
    return m
if __name__=='__main__':
    import sys
    for p in sys.argv[1:]:
        a=ld(p); m=silhouette(a); ys,xs=np.nonzero(m)
        print(p.split('taylor/')[-1], a.shape[1],a.shape[0],'crown',ys.min(),'sole',ys.max(),'x',xs.min(),xs.max())
