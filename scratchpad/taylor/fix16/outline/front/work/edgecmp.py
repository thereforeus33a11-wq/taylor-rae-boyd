"""edgecmp.py: subpixel x of the luma-100 crossing along rows, bare vs clothed, in given boxes."""
import sys
import numpy as np
from PIL import Image
L=lambda p:np.array(Image.open(p).convert("RGB")).astype(float)@np.array([0.2126,0.7152,0.0722])
b=L(sys.argv[1]); c=L(sys.argv[2])
def cross(row,x0,x1,side):
    # first crossing from the background side: side=-1 scans left->right (bg on left), +1 scans right->left
    xs=range(x0,x1-1) if side<0 else range(x1-1,x0,-1)
    for x in xs:
        x2=x+(1 if side<0 else -1)
        if row[x]>=100 and row[x2]<100:
            t=(row[x]-100)/(row[x]-row[x2]); return x+t*(x2-x)
    return np.nan
for spec in sys.argv[3:]:
    nm,x0,y0,x1,y1,side=spec.split(":"); x0,y0,x1,y1,side=map(int,(x0,y0,x1,y1,side))
    d=[]
    for y in range(y0,y1):
        xb=cross(b[y],x0,x1,side); xc=cross(c[y],x0,x1,side); d.append((y,xb,xc,xc-xb))
    D=np.array([r[3] for r in d]); ok=np.isfinite(D)
    bad=[(r[0],round(r[3],2)) for r in d if np.isfinite(r[3]) and abs(r[3])>0.05]
    print(f"{nm}: rows {y0}-{y1} max|dx|={np.nanmax(np.abs(D)):.3f} mean|dx|={np.nanmean(np.abs(D)):.3f} rows>0.05: {len(bad)} first/last {bad[:2]} {bad[-2:]}")
