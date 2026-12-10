import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.ndimage import gaussian_filter
SRC, DST = sys.argv[1], sys.argv[2]
CANON = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png'
A = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
Cn = np.asarray(Image.open(CANON).convert('RGB')).astype(np.float32)
DX, DY = -1, 4                               # canon brow unit moved to the revised face's brow height (matches the barbell)
S = np.roll(np.roll(Cn, DY, 0), DX, 1)      # S(x,y) = canon(x-DX, y-DY)
H, W = A.shape[:2]
yy, xx = np.mgrid[0:H, 0:W]
box = (xx >= 857) & (xx <= 942) & (yy >= 300) & (yy <= 350)
def dark(I): return (I.mean(2) < 95)
mC = dark(S) & box & ~((xx > 900) & (yy > 341))
mA = dark(A) & box & ~((xx > 900) & (yy > 341))
m = ndi.binary_dilation(mC | mA, iterations=3)
m &= (xx >= 858)
mf = gaussian_filter(m.astype(np.float32), 1.2)
mf[xx < 858] = 0
mf = np.clip(mf*1.25, 0, 1)
# match the canon skin tone to the revised skin in a ring around the brow
ring = ndi.binary_dilation(m, iterations=6) & ~ndi.binary_dilation(m, iterations=2) & ~dark(A) & ~dark(S) & box
off = (A[ring].mean(0) - S[ring].mean(0))
print('ring px', int(ring.sum()), 'tone offset', off.round(1))
skin = ~dark(S)
Sadj = S + (gaussian_filter(skin.astype(np.float32), 1.0)[..., None]*off[None, None, :])
out = A*(1-mf[..., None]) + Sadj*mf[..., None]
Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)).save(DST)
Image.fromarray((mf*255).astype(np.uint8)[280:370, 830:960]).resize((520, 360), Image.NEAREST).save('brow_mask.png')
# clean the leftover inner end of the old brow (it sat 4-6 px lower, under the white lock tip):
# where the result is still dark but the canon (hair at canon position) is light, take the canon pixel
O = np.asarray(Image.open(DST).convert('RGB')).astype(np.float32)
J = (xx >= 851) & (xx <= 859) & (yy >= 336) & (yy <= 350)
r = J & (O.mean(2) < 125) & (Cn.mean(2) > 140)
rf = np.clip(gaussian_filter(r.astype(np.float32), 0.6)*1.6, 0, 1)
rf[~ndi.binary_dilation(J, iterations=1)] = 0
O = O*(1-rf[..., None]) + Cn*rf[..., None]
print('inner-end px replaced', int(r.sum()))
Image.fromarray(np.clip(O, 0, 255).round().astype(np.uint8)).save(DST)
