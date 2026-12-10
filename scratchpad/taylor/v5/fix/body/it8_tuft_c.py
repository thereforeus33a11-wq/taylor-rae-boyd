import numpy as np, cv2
from lib import *
X0,Y0,X1,Y1 = 720,982,834,1036
alpha = np.load('tuft_alpha.npy'); H,W = alpha.shape
frac = np.nan_to_num(np.load('tuft_frac.npy'))
a = load('st7.png').astype(float)[Y0:Y1,X0:X1]; LL = lum(a)
other = (LL < 70) | (a[...,2] > a[...,0])
Mh = alpha > 0.4
CX, CY = 777-X0, 1050-Y0
yy, xx = np.mgrid[0:H,0:W]
r = np.hypot(xx-CX, yy-CY); th = np.degrees(np.arctan2(xx-CX, CY-yy))   # 0 = up
bins = np.round(th/2).astype(int)
Rmax = {}; Rb = {}
for b in np.unique(bins[Mh]):
    sel = Mh & (bins==b)
    Rmax[b] = r[sel].max()
    so = other & (bins==b) & (yy > 30)
    Rb[b] = r[so].max() if so.any() else r[sel].min()
zr = np.zeros((H,W))
for b in Rmax:
    sel = Mh & (bins==b)
    L0 = Rb[b]; L1 = Rmax[b]
    if L1 - L0 < 6: continue
    f = (r - L0)/(L1 - L0)
    zr[sel] = f[sel]
np.save('tuft_zr.npy', zr)
z = np.maximum(np.clip((zr-0.6)/0.4,0,1), np.clip((frac-0.6)/0.4,0,1))
np.save('tuft_z.npy', z)
vis = np.zeros((H,W,3)); vis[...,0] = alpha*255; vis[...,1] = z*255*Mh
Image.fromarray(vis.astype(np.uint8)).resize((W*5,H*5),Image.NEAREST).save('s8_z5x.png')
