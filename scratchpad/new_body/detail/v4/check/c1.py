import numpy as np
from PIL import Image
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
ld=lambda p: np.asarray(Image.open(B+p).convert('RGB')).astype(np.int16)
T5=ld('tall5/T5.png'); T7={e:ld(f'detail/v3/T7_{e}.png') for e in ['E1','E2']}
T8={e:ld(f'detail/v4/T8_{e}.png') for e in ['E1','E2']}
R4={e:ld(f'detail/v4/r5/prev/T8_{e}_round4.png') for e in ['E1','E2']}
def lab(a):
    a=a/255.; a=np.where(a>0.04045,((a+0.055)/1.055)**2.4,a/12.92)
    M=np.array([[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]])
    x=a@M.T/np.array([0.95047,1,1.08883]); f=np.where(x>0.008856,np.cbrt(x),7.787*x+16/116)
    return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
for e in ['E1','E2']:
    d=np.abs(T8[e]-R4[e]).max(-1)>0; ys,xs=np.nonzero(d); print(e,'vs r4',d.sum(), xs.min() if d.any() else '',xs.max() if d.any() else '',ys.min() if d.any() else '',ys.max() if d.any() else '')
    d=np.abs(T8[e]-T7[e]).max(-1)>0; ys,xs=np.nonzero(d); print(e,'vs T7',d.sum(),xs.min(),xs.max(),ys.min(),ys.max())
    d5=np.abs(T8[e]-T5).max(-1)>0; print(e,'vs T5',d5.sum())
print('E1vsE2 T8',(np.abs(T8['E1']-T8['E2']).max(-1)>0).sum(),'T7',(np.abs(T7['E1']-T7['E2']).max(-1)>0).sum(),'R4',(np.abs(R4['E1']-R4['E2']).max(-1)>0).sum())
# diff E1-E2 differing locations bbox
d=np.abs(T8['E1']-T8['E2']).max(-1)>0; ys,xs=np.nonzero(d); print('E1E2 bbox',xs.min(),xs.max(),ys.min(),ys.max())
# ink check: T5 L<60 lightened
L5=lab(T5)[...,0]
for e in ['E1','E2']:
    L8=lab(T8[e])[...,0]; L7=lab(T7[e])[...,0]
    ink=L5<60
    lt=ink&(L8>L5+3)
    ys,xs=np.nonzero(lt); print(e,'ink lightened >3L',lt.sum())
    for (x0,x1,y0,y1) in [(480,600,1040,1160),(1480,1760,1160,1360),(120,280,1360,1440)]:
        s=lt[y0:y1,x0:x1].sum(); s7=(ink&(L7>L5+3))[y0:y1,x0:x1].sum(); print('  region',x0,y0,'T8',s,'T7',s7)
    if lt.any():
        print('  sample', list(zip(xs[:20],ys[:20])))
np.save(B+'detail/v4/check/L5.npy',L5)
