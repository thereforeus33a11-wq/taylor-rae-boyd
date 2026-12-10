import sys, numpy as np
from scipy import ndimage as ndi
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0,T+'/fix16/defs/tools')
import deflib as dl
b=dl.load_rgb(T+'/fix14/back/bare_v14.png').astype(float)
L=dl.luma(b)
Bc=ndi.median_filter(L,9)
def cleftX(y):
    ys=[1032,1044,1056,1072,1080,1136,1150,1170,1182,1192,1200]
    xs=[827,828.5,830.5,832.5,833.5,833.5,832.5,831.5,830.5,829,828]
    return np.interp(y,ys,xs)
H,W=L.shape
dom=np.zeros((H,W),bool)
for y in range(1098,1214):
    xr=int(cleftX(min(y,1200)))-5 if y<=1200 else 818-(y-1200)//2
    dom[y,762:xr]=True
# harmonic fill
idx=-np.ones((H,W),int); ys,xs=np.nonzero(dom); idx[ys,xs]=np.arange(len(ys))
n=len(ys); A=lil_matrix((n,n)); rhs=np.zeros(n)
for k,(y,x) in enumerate(zip(ys,xs)):
    A[k,k]=4
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
        yy,xx=y+dy,x+dx
        if dom[yy,xx]: A[k,idx[yy,xx]]=-1
        else: rhs[k]+=Bc[yy,xx]
sol=spsolve(A.tocsr(),rhs)
Bref=Bc.copy(); Bref[ys,xs]=sol
depth=1-Bc/Bref
np.save(T+'/fix16/defs/back/work/r1/blob_depth.npy',depth)
np.set_printoptions(linewidth=250)
xs_=list(range(762,830,4))
print('depth % (x across, y down)')
print('     '+' '.join(f'{x:4d}' for x in xs_))
for y in range(1098,1216,6):
    print(f'{y:4d} '+' '.join(f'{100*depth[y,x]:4.1f}' for x in xs_))
print('max depth',depth[dom].max(), 'at', np.unravel_index(np.argmax(np.where(dom,depth,-1)),depth.shape))
