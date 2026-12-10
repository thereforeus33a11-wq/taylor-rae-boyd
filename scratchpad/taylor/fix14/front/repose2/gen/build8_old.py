"""Stage 8: lighter ink on the feet (both images: the toes are the same in both), background smear beside the
left forearm (old hand erase) cleaned."""
import numpy as np, cv2, sys
RP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose2/'
sys.path.insert(0, RP)
from geom import *
from seg2 import ld
from build_util import *
from scipy.ndimage import grey_erosion
SC = ld(RP + 'stage7_C.png'); SB = ld(RP + 'stage7_B.png')
C0 = ld(RP + '../clothed_v14a.png')
PLATE = np.concatenate([C0[:, 20:320]] * (W // 300 + 2), 1)[:, :W]
yy, xx = np.mgrid[0:H, 0:W]
INK = np.array([20, 12, 10], np.float32)

def thin_ink(img, zone, amt=0.55):
    mx = img.max(2)
    a = np.clip((95 - mx) / 75.0, 0, 1) * zone          # near-black ink only (not the maroon straps)
    a_er = grey_erosion(a, footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool))
    a_new = a * (1 - amt) + np.minimum(a, a_er) * amt
    ink = a > 0.05
    base = inpaint(img, dil(ink, 1), 3)
    out = img.copy()
    m = ink & (a_new < a - 0.02)
    an = a_new[..., None]
    rec = INK * an + base * (1 - an)
    out[m] = rec[m]
    return out

zone = ((yy >= 2286) & (yy <= 2430) & (xx >= 560) & (xx <= 1060)).astype(np.float32)
same = (np.abs(SC - SB).max(2) <= 2)
SB = thin_ink(SB, zone, 0.6)
# clothed: take the bare result only where the two images were identical (toes, feet skin); straps untouched
take = same & (zone > 0)
SC[take] = SB[take]

# background beside the forearms (rows 900-1060): pixels outside the outline back to the plain background
for img in (SC, SB):
    L = img.mean(2)
    for y in range(900, 1062):
        d = np.nonzero(L[y, 440:540] < 70)[0]
        if len(d):
            xo = 440 + d.min()
            seg = slice(400, xo - 3)
            dev = np.abs(img[y, seg] - PLATE[y, seg]).max(1)
            sel = np.arange(400, xo - 3)[dev > 4]
            img[y, sel] = PLATE[y, sel]
        d = np.nonzero(L[y, 1060:1160] < 70)[0]
        if len(d):
            xo = 1060 + d.max()
            sel = np.arange(xo + 4, 1200)
            dev = np.abs(img[y, sel] - PLATE[y, sel]).max(1)
            sel = sel[dev > 4]
            img[y, sel] = PLATE[y, sel]
sv(SC, RP + 'stage8_C.png'); sv(SB, RP + 'stage8_B.png')
print('done')
