import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(int)
def contour(A,side,y,xr):
    row=A[y]; lum=row.mean(1); sat=row.max(1)-row.min(1); fg=(lum<120)|(sat>40)
    xs=np.nonzero(fg[xr[0]:xr[1]])[0]; return xr[0]+(xs.min() if side=='L' else xs.max())
# per view: neckline-top row (where tee starts at front) and hem row
for v,side,xr,ytop,yhem,ystom in [('hisleft','L',(450,900),600,840,870),('hisright','R',(780,1250),572,812,860)]:
    A=load(f'{S}/chest_flat/final/clothed_{v}.png'); sgn=-1 if side=='L' else 1
    c={y:contour(A,side,y,xr) for y in range(ytop,ystom+1)}
    x0,x1=c[ytop],c[yhem]
    out=[]
    for y in range(ytop,yhem+1,20):
        xc=x0+(y-ytop)/(yhem-ytop)*(x1-x0); out.append(f'{y}:{(c[y]-xc)*sgn:+.1f}')
    ang=np.degrees(np.arctan2(abs(x1-x0),yhem-ytop))
    print(v,'tee front top',(x0,ytop),'hem front',(x1,yhem),'lean %.1f deg'%ang,'| hem ahead of stomach(y%d) by %d px'%(ystom,(x1-c[ystom])*sgn))
    print('   bow vs top-hem chord:',' '.join(out))
