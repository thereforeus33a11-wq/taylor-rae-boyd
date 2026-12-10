import numpy as np
from PIL import Image
def L(p): return np.array(Image.open(p).convert('RGB')).astype(np.float32)
def gr(img): return img[...,1]/np.maximum(img[...,0],1)
def isskin(img): return (img[...,0]>img[...,2]+30)&(img.mean(-1)>100)
def hem_curve(C, xs, y0=1030, y1=1260):
    out={}
    sk=isskin(C)
    for x in xs:
        col=sk[y0:y1,x]
        # first skin run that starts after a non-skin run (denim) -> skin below hem
        ys=np.nonzero(col)[0]
        if len(ys)==0: out[x]=None; continue
        out[x]=y0+ys.min()
    return out
def tan_curve(B, xs, ystart, y1=1260, thr=0.75):
    out={}
    r=gr(B)
    for x in xs:
        y=ystart[x] if isinstance(ystart,dict) else ystart
        if y is None: out[x]=None; continue
        col=r[int(y):y1,x]; sk=isskin(B)[int(y):y1,x]
        t=np.nonzero((col<thr)&sk)[0]
        if len(t)==0: out[x]=None; continue
        # subpixel: interpolate
        k=t.min(); 
        if k>0:
            a=col[k-1]; b=col[k]; f=(a-thr)/max(a-b,1e-3); out[x]=int(y)+k-1+f
        else: out[x]=int(y)+k
    return out
