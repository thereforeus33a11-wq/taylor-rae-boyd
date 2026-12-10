import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0,T+'/fix16/defs/tools'); sys.path.insert(0,T+'/fix16/defs/back/work')
import deflib as dl
import gen
b=dl.load_rgb(T+'/fix14/back/bare_v14.png'); L=dl.luma(b.astype(float))
fm=dl.figure_masks(b)
g=gen.trace_geometry(L)
cy,cx=g['cleft']; print('cleft y',cy[0],cy[-1],'x at 1060,1110,1160,1200',[round(float(np.interp(y,cy,cx)),1) for y in (1060,1110,1160,1200)])
print('Yl',list(zip(g['Yl'][0],np.round(g['Yl'][1],1))))
print('Yr',list(zip(g['Yr'][0],np.round(g['Yr'][1],1))))
dom=np.load('r1/blob_dom.npy')
reg=gen.cheek_region(g,'L',L.shape)
Bc=gen.skin_luma_clean(b,L,dom|ndi.binary_dilation(dom,iterations=3))
Bh=gen.harmonic_fill(Bc,dom)
depth=1-Bc/Bh
np.save('r2/blob_depth.npy',depth*dom)
Pb=gen.boundary_polyline(g,'L')
Y,X=np.mgrid[0:L.shape[0],0:L.shape[1]].astype(float)
for y in range(1090,1216,10):
    xs=np.arange(740,830)
    d=depth[y,740:830]; m=dom[y,740:830]
    row=' '.join(f'{v*100:4.1f}' if mm else '  . ' for v,mm in zip(d[::4],m[::4]))
    print(y,row)
