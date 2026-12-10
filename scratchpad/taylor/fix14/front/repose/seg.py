import numpy as np, cv2
from PIL import Image
def ld(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def region(img, seed, ink_thr=95, tol=None, maxbox=None, close=1):
    """flood region from seed bounded by ink (dark) pixels."""
    g=img.mean(2)
    bar=(g<ink_thr).astype(np.uint8)
    if close>0: bar=cv2.dilate(bar,np.ones((2*close+1,2*close+1),np.uint8)) if close>1 else bar
    free=(1-bar)
    if maxbox is not None:
        x0,y0,x1,y1=maxbox; m=np.zeros_like(free); m[y0:y1,x0:x1]=1; free=free*m
    n,lab=cv2.connectedComponents(free.astype(np.uint8),connectivity=4)
    return lab==lab[seed[1],seed[0]]
