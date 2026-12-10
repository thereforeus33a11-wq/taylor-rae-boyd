import numpy as np, cv2
from PIL import Image
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.int16)
def figmask(a):
    r,g,b=a[...,0],a[...,1],a[...,2]
    mx=np.maximum(np.maximum(r,g),b); mn=np.minimum(np.minimum(r,g),b)
    neutral=(mx-mn)<10
    bgish=neutral&(mn>180)
    m=(~bgish).astype(np.uint8)
    # remove small specks
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    # keep largest component
    n,lab,st,_=cv2.connectedComponentsWithStats(m,8)
    if n>1:
        k=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); m=(lab==k).astype(np.uint8)
    # fill holes
    h,w=m.shape; ff=m.copy(); mm=np.zeros((h+2,w+2),np.uint8)
    inv=(1-m).astype(np.uint8)
    cv2.floodFill(inv,mm,(0,0),2)
    m=np.where(inv==1,1,m)
    return m.astype(bool)
