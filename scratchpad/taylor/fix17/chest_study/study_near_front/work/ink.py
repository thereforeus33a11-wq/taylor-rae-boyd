import numpy as np, sys
from PIL import Image
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def trace(fn, xs, ylo, yhi, thr=110):
    a=np.array(Image.open(U+fn).convert('RGB')).astype(int)
    L=(0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2])
    out=[]
    for x in xs:
        lo,hi=ylo(x),yhi(x)
        col=L[lo:hi,x]
        if len(col)==0: out.append((x,None,None)); continue
        i=int(np.argmin(col)); v=col[i]
        out.append((x, lo+i if v<thr else None, int(v)))
    return out
if __name__=='__main__':
    pass
