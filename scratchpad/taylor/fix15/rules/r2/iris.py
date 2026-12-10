"""M2 helper: cyan iris components (size, aspect) per head."""
import sys, numpy as np, cv2
from PIL import Image
for p in sys.argv[1:]:
    a=np.asarray(Image.open(p).convert('RGB')).astype(int)[:520]
    r,g,b=a[...,0],a[...,1],a[...,2]
    cy=(g>150)&(b>150)&(r<140)&(np.abs(g-b)<70)
    n,lab,st,cen=cv2.connectedComponentsWithStats(cy.astype(np.uint8))
    comps=[(st[i],cen[i]) for i in range(1,n) if st[i][4]>30]
    print(p.split('fix15/')[-1], 'iris comps:')
    for s,c in comps:
        x,y,w,h,ar=s; print(f'   bbox x {x}-{x+w-1} y {y}-{y+h-1}  w {w} h {h}  w/h {w/h:.2f} area {ar} centre ({c[0]:.0f},{c[1]:.0f})')
