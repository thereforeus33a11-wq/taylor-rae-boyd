import numpy as np
from PIL import Image
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def med(src,box):
    a=np.array(Image.open(U+src).convert('RGB')).astype(int)
    x0,y0,x1,y1=box; s=a[y0:y1,x0:x1].reshape(-1,3)
    return tuple(int(v) for v in np.median(s,axis=0))
def darkest(src,box):
    a=np.array(Image.open(U+src).convert('RGB')).astype(int)
    x0,y0,x1,y1=box; s=a[y0:y1,x0:x1].reshape(-1,3); L=s@np.array([299,587,114])
    return tuple(int(v) for v in s[np.argmin(L)])
