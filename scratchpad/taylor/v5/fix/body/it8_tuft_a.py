# analysis stage for the tuft: background skin, hair alpha, strand fraction
import sys, numpy as np, cv2
from collections import deque
from lib import *
src = sys.argv[1]
a = load(src).astype(float); L = lum(a)
X0,Y0,X1,Y1 = 720,982,834,1036
A = a[Y0:Y1, X0:X1]; LL = L[Y0:Y1, X0:X1]
R,G,B = A[...,0],A[...,1],A[...,2]
gr = G/np.maximum(R,1)
other = (LL < 70) | (B > R)                # ink, denim
hairish = (gr > 0.745) & ~other
near = cv2.dilate((gr > 0.79).astype(np.uint8), np.ones((3,3),np.uint8)).astype(bool)
seed = (~hairish) & (~near) & (~other)
# harmonic background over non-seed, non-other pixels
bg = A.copy(); free = (~seed) & (~other)
# init: row-wise nearest seed mean
for k in range(3):
    ch = bg[...,k]; ch[free] = np.nan
    m = np.nanmean(ch); ch[np.isnan(ch)] = m
okw = (~other).astype(float)
for it in range(800):
    num = np.zeros_like(bg); den = np.zeros(bg.shape[:2])
    for sh,ax in ((1,0),(-1,0),(1,1),(-1,1)):
        w = np.roll(okw,sh,ax); num += np.roll(bg,sh,ax)*w[...,None]; den += w
    nb = num/np.maximum(den,1e-6)[...,None]
    upd = free & (den > 0)
    bg[upd] = nb[upd]
HC = h2r('#E3CDA6')
d = HC[None,None,:] - bg
alpha = np.clip(((A-bg)*d).sum(-1)/np.maximum((d*d).sum(-1),1), 0, 1)
alpha[other] = 0
np.save('tuft_bg.npy', bg); np.save('tuft_alpha.npy', alpha)
im = Image.fromarray((alpha*255).astype(np.uint8)).resize(((X1-X0)*5,(Y1-Y0)*5), Image.NEAREST); im.save('s8_alpha5x.png')
save(np.concatenate([A, bg],1), 's8_bg_vs.png')
Image.open('s8_bg_vs.png').resize(((X1-X0)*2*4,(Y1-Y0)*4),Image.NEAREST).save('s8_bg_vs4x.png')
print('alpha>0.5 coverage in tuft box', (alpha>0.5).mean())
