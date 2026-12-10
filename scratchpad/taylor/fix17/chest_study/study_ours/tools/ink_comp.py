import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
def luma(a): return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def comp(f, seed, box, thr):
    a=np.array(Image.open(P+f).convert('RGB')).astype(float)
    x0,y0,x1,y1=box
    L=luma(a)[y0:y1,x0:x1]
    m=L<thr
    lab,n=ndi.label(m, structure=np.ones((3,3)))
    l=lab[seed[1]-y0, seed[0]-x0]
    if l==0:
        # nearest dark
        ys,xs=np.where(m); d=(xs+x0-seed[0])**2+(ys+y0-seed[1])**2; i=np.argmin(d); l=lab[ys[i],xs[i]]
    ys,xs=np.where(lab==l)
    return xs+x0, ys+y0, L, a
if __name__=='__main__':
    f=sys.argv[1]; seed=tuple(map(int,sys.argv[2].split(','))); box=tuple(map(int,sys.argv[3].split(','))); thr=float(sys.argv[4])
    xs,ys,L,a=comp(f,seed,box,thr)
    print('n',len(xs),'x',xs.min(),xs.max(),'y',ys.min(),ys.max())
    # per column extents
    for x in range(xs.min(), xs.max()+1, 3):
        sel=ys[xs==x]
        if len(sel): print(x, sel.min(), sel.max())
