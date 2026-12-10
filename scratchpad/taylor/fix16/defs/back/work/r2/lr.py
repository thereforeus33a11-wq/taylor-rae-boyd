import sys, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0,'.')
import gen, deflib as dl
T=gen.T
b=dl.load_rgb(T+'/fix14/back/bare_v14.png'); Lb=dl.luma(b.astype(float))
c=dl.load_rgb(sys.argv[1] if len(sys.argv)>1 else T+'/fix16/defs/back/out/back_bare_defs_composite.png'); Lc=dl.luma(c.astype(float))
g=gen.trace_geometry(Lb); cy,cx=g['cleft']
mb=ndi.median_filter(Lb,7); mc=ndi.median_filter(Lc,7)
print('d:        '+' '.join(f'{d:4d}' for d in range(3,88,6)))
for y in range(1050,1216,10):
    xc=np.interp(y,cy,cx) if y<=cy[-1] else 830
    xl=[int(round(xc-d)) for d in range(3,88,6)]; xr=[int(round(xc+d)) for d in range(3,88,6)]
    print(f'{y} L comp '+' '.join(f'{int(mc[y,x]):4d}' for x in xl)+'   base '+' '.join(f'{int(mb[y,x]):4d}' for x in xl[:8]))
    print(f'{y} R comp '+' '.join(f'{int(mc[y,x]):4d}' for x in xr)+'   base '+' '.join(f'{int(mb[y,x]):4d}' for x in xr[:8]))
