"""Front logo move: find the smallest right-shift s for a raise r so the print clears the collar trim (>=3 px)
and stays on the shirt; print = red comps inside x 840-920, y 538-590 (JIM'S + DELIVERY)."""
import numpy as np
from PIL import Image
a=np.asarray(Image.open('inputs/front/clothed_v14clean.png').convert('RGB')).astype(int)
r,g,b=a[...,0],a[...,1],a[...,2]
red=(r>140)&(g<110)&(b<110)&(r-g>70)
pr=np.zeros_like(red); pr[538:592,840:920]=red[538:592,840:920]
ys,xs=np.nonzero(pr); print('print bbox',xs.min(),ys.min(),xs.max(),ys.max())
# collar trim: red pixels above the print region, x 800-1000, y 440-540, take bottom per column
trim=np.zeros_like(red); trim[440:538,800:1000]=red[440:538,800:1000]
tb={x:(np.where(trim[:,x])[0].max() if trim[:,x].any() else None) for x in range(840,1000)}
print('trim bottom', {x:tb[x] for x in range(840,1000,10)})
# shirt mask (white/light grey) for 'stays on shirt'
shirt=(r>200)&(g>200)&(b>200)&(np.abs(r-b)<25)
for rr in (22,24,26):
    for s in range(0,61,2):
        ok=True; minclear=99
        for y,x in zip(ys,xs):
            ny,nx=y-rr,x+s
            t=tb.get(nx)
            if t is not None and ny<t+4: ok=False; break
        # on shirt: the moved print bbox (expanded 3) must be shirt or print in the source
        if ok:
            y0,y1,x0,x1=ys.min()-rr-3,ys.max()-rr+3,xs.min()+s-3,xs.max()+s+3
            box=shirt[y0:y1,x0:x1]|red[y0:y1,x0:x1]
            frac=box.mean()
            print(f'raise {rr} shift {s}: bbox x {xs.min()+s}-{xs.max()+s} y {ys.min()-rr}-{ys.max()-rr}; shirt/print share in box {frac:.3f}')
            break
