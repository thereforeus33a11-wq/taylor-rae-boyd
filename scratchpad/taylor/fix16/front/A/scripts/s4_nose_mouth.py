"""Step 4: nose and mouth, original pixels, rigid moves.

Nose (bridge line, stroke, tip, small highlight, nostril dash): rotated
+4.99 deg about its tip (789.5, 329.5) to undo the roll, 4x supersampled,
edge-limited re-sharpened, then moved so the tip is on the axis.
Mouth (one thin tapered line): rotated +6.70 deg about its centre
(813.0, 355.65) so it is level, same resampling, centred on x = 800.
The old nose and mouth are cleared first with an exact harmonic fill from the
surrounding skin (freckle dots are not used as boundary values).

Input: work/eyes_<v>.png. Output: work/nm_<v>.png.
"""
import sys
import numpy as np
from scipy import ndimage as ndi
from common import *
from fill import laplace
from s3_eyes import warp_layer

NOSE_TIP = (789.5, 329.5)
NOSE_TIP_NEW = (799.0, 329.5)
NOSE = [(781, 297), (789, 297), (791, 309), (793, 317), (807, 318), (808, 326), (796, 327),
        (793, 333), (783, 333), (778, 322), (779, 310)]
MOUTH_C = (813.0, 355.65)
MOUTH_C_NEW = (800.0, 356.0)
MOUTH = [(789, 351), (812, 349), (837, 348), (837, 358), (812, 362), (789, 363)]


def main(v):
    a = load(f'{WORK}/eyes_{v}.png')
    H, W = a.shape[:2]
    Y = luma(a)
    R, G = a[..., 0], a[..., 1]
    skin = (R - G >= 34) & (Y > 120)
    dots = ndi.binary_dilation(Y < ndi.median_filter(Y, 9) - 10, iterations=1)
    pn = poly_mask((H, W), NOSE) > 0
    pm = poly_mask((H, W), MOUTH) > 0
    # stickers (feathered inside their own skin margin)
    an = feather(ndi.binary_erosion(pn, iterations=1).astype(np.float32), 0.8)
    am = feather(ndi.binary_erosion(pm, iterations=1).astype(np.float32), 0.8)
    Mn = rot_M(4.99, NOSE_TIP[0], NOSE_TIP[1], NOSE_TIP_NEW[0] - NOSE_TIP[0], NOSE_TIP_NEW[1] - NOSE_TIP[1])
    Mm = rot_M(6.70, MOUTH_C[0], MOUTH_C[1], MOUTH_C_NEW[0] - MOUTH_C[0], MOUTH_C_NEW[1] - MOUTH_C[1])
    nR, naR = warp_layer(a, an, Mn, (760, 285, 830, 345))
    mR, maR = warp_layer(a, am, Mm, (770, 335, 850, 375))
    # clear the old ones
    hole = pn | pm
    known = ~hole & skin & ~dots
    plate = laplace(a, hole, known)
    out = plate * (1 - naR[..., None]) + nR * naR[..., None]
    out = out * (1 - maR[..., None]) + mR * maR[..., None]
    save(out, f'{WORK}/nm_{v}.png')
    zoom(out, (760, 286, 850, 370), 6, f'{WORK}/nm_{v}_zoom.png', step=5)
    for nm, M, pts in (('nose', Mn, [(789.5, 329.5), (800.5, 323.0)]), ('mouth', Mm, [(793.0, 358.0), (833.0, 353.3)])):
        print(v, nm, [[round(c, 1) for c in apply_pt(M, p)] for p in pts])


if __name__ == '__main__':
    for v in (sys.argv[1:] or ['clothed', 'bare']):
        main(v)
