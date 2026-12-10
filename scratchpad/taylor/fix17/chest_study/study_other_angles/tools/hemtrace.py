import numpy as np
from PIL import Image
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def load(src):
    return np.array(Image.open(U+src).convert('RGB')).astype(int)
def lum(p): return (p[...,0]*299+p[...,1]*587+p[...,2]*114)//1000
def trace(a, x, y0, y1, fold_search=90, pale_thr=195, ink_thr=80, redmin=100):
    col=a[y0:y1,x]; L=lum(col)
    red=(col[:,0]>redmin)&(col[:,0]>2.2*col[:,1])&(col[:,0]>1.8*col[:,2])
    ys=np.where(red)[0]
    if len(ys)==0: return None
    r0=ys[0]; r1=r0
    while r1+1<len(red) and red[r1+1]: r1+=1
    t=r0
    while t-1>=0 and L[t-1]<120: t-=1
    b=r1
    while b+1<len(L) and L[b+1]<110: b+=1
    # pale strip: skip up to 2 transition px then count px with L>=pale_thr
    p=b; k=b+1
    while k<len(L) and k<=b+2 and L[k]<pale_thr: k+=1
    p0=k
    while k<len(L) and L[k]>=pale_thr: k+=1
    pale=(y0+p0, y0+k-1) if k>p0 else None
    pe=k-1
    f0=None
    for j in range(max(pe,b)+1,min(len(L),b+fold_search)):
        if L[j]<ink_thr: f0=j; break
    f1=f0
    if f0 is not None:
        while f1+1<len(L) and L[f1+1]<ink_thr: f1+=1
    return dict(x=x, top=int(y0+t), red=(int(y0+r0),int(y0+r1)), bot=int(y0+b),
                pale=None if pale is None else (int(pale[0]),int(pale[1])),
                fold=None if f0 is None else (int(y0+f0),int(y0+f1)))
