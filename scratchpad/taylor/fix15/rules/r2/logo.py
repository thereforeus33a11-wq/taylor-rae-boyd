"""Logo (red print) extent on the shirt: red pixels inside a chest box, excluding the trims (rows given)."""
import sys, numpy as np, cv2
from PIL import Image
def red(a):
    r,g,b=a[...,0],a[...,1],a[...,2]
    return (r>140)&(g<110)&(b<110)&(r-g>70)
def go(p,x0,y0,x1,y1):
    a=np.asarray(Image.open(p).convert('RGB')).astype(int)
    m=red(a[y0:y1,x0:x1]).astype(np.uint8)
    n,lab,st,cen=cv2.connectedComponentsWithStats(m)
    comps=[st[i] for i in range(1,n) if st[i][4]>=6]
    print(p.split('taylor/')[-1], f'box {x0},{y0}-{x1},{y1}: {len(comps)} red comps')
    xs=[];ys=[]
    for x,y,w,h,ar in sorted(comps,key=lambda s:s[0]):
        print(f'   x {x0+x}-{x0+x+w-1} y {y0+y}-{y0+y+h-1} area {ar}')
for spec in sys.argv[1:]:
    p,*b=spec.split(':'); go(p,*map(int,b[0].split(',')))
