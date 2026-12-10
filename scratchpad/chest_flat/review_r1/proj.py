import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(int)
def contour(A,side,y,xr):
    row=A[y]; lum=row.mean(1); sat=row.max(1)-row.min(1); fg=(lum<120)|(sat>40)
    xs=np.nonzero(fg[xr[0]:xr[1]])[0]; return xr[0]+(xs.min() if side=='L' else xs.max())
for v,side,xr,ya,yb in [('hisleft','L',(450,900),560,870),('hisright','R',(780,1250),550,860)]:
    for tag,p in [('orig',f'{S}/venice_help/turnaround/final/clothed_{v}.png'),('new',f'{S}/chest_flat/final/clothed_{v}.png')]:
        A=load(p); c={y:contour(A,side,y,xr) for y in range(ya,yb+1)}
        P0=np.array([c[ya],ya],float); P1=np.array([c[yb],yb],float); t=P1-P0; t/=np.linalg.norm(t); n=np.array([-t[1],t[0]])
        sgn=-1 if side=='L' else 1
        best=max(((sgn*(c[y]-P0[0])*1.0, y) for y in [ya]), key=lambda z:z[0])
        ds=[]
        for y in range(ya,yb+1):
            q=np.array([c[y],y],float)-P0
            # forward = component along x direction sign, take perpendicular distance signed so forward positive
            d=abs(q[0]*t[1]-q[1]*t[0]); 
            # sign: is point forward of chord?
            xc=P0[0]+ (y-ya)/(yb-ya)*(P1[0]-P0[0])
            fwd=(c[y]-xc)*sgn
            ds.append((d if fwd>0 else -d,y))
        m=max(ds); mc=max(z for z in ds if z[1]<=800); print("   chest-only (y<=800) max %.1f at y %d"%mc)
        print(v,tag,'chord',tuple(P0.astype(int)),tuple(P1.astype(int)),'max forward perp px %.1f at y %d'%m)
