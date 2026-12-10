"""eyes.py - v14's crisp eye (via v16face, which is v14's eye straightened by one supersampled resample) as an RGBA
layer, placed rigidly (whole-pixel move) at v15face r1's image-right eye, and its mirror at the image-left eye.

v16face R eye: iris (849.74, 270.58). r1 R iris (853.58, 273.64) -> move (+4, +3), iris lands at (853.74, 273.58).
Mirror about x = 799.5 (pixel x -> 1599 - x): L iris lands at (745.26, 273.58) (r1 L iris 745.64, 272.94).
The eye is copied as it is: liner, lashes, wing, star, iris, whites, lid crease and lid shading. Hair pixels of
v16face (the strand beside the wing, the lock edge at the inner corner) are left out; over hair the wing comes as
ink with its anti-aliased coverage, so it sits on whatever is under it.
"""
import os
import sys

import cv2
import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
F17 = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(F17, 'tools'))
from f17lib import load_rgb, luma, ink_coverage, V14_INK  # noqa: E402

V16 = os.path.join(F17, '..', 'front', 'bare_v16face.png')
SHIFT = (4, 3)
MIRROR_C = 1599  # x -> 1599 - x


def eye_layer_v16():
    """RGBA (H,W,4 float, colour 0..255, alpha 0..1) of v16's image-right eye in v16 coordinates."""
    img = load_rgb(V16)
    H, W = img.shape[:2]
    Y = luma(img)
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    yy, xx = np.mgrid[0:H, 0:W]
    # skin-side core: the eye opening, liner, lashes, lid crease and lid shading, inside a hand polygon that stays
    # clear of the hair strand (872,232)-(888,262), the hair right of it and the lock edge at the inner corner
    core = np.zeros((H, W), np.uint8)
    poly = np.array([[811, 272], [814, 265], [821, 256], [830, 249], [842, 244.5], [858, 243.5], [869, 245],
                     [877, 249.5], [881, 256], [884, 262], [880, 272], [870, 284], [858, 289], [838, 289],
                     [824, 285], [815, 279]], np.float64)
    cv2.fillPoly(core, [np.rint(poly * 4).astype(np.int32)], 1, lineType=cv2.LINE_8, shift=2)
    core = core > 0
    # wing over the hair: dark pixels connected to the liner, right of the core, in the wing box
    dark = Y < 150
    lab_, n = ndi.label(dark & (xx >= 860) & (xx <= 912) & (yy >= 246) & (yy <= 274))
    seed = lab_[262, 870] if lab_[262, 870] else lab_[260, 872]
    wing = (lab_ == seed) if seed else np.zeros_like(dark)
    # cut the hair strand off the wing: keep only wing pixels below the strand line through (872,232)-(888,262)
    # extended, or right of x 886 (the wing tip itself)
    side = (xx - 872) * (262 - 232) - (yy - 232) * (888 - 872)   # > 0: right/below the strand line
    wing &= (side > -30) | (xx >= 889)
    wing &= ~core
    wing &= ~((yy < 254) & (xx >= 888) & (xx < 897))          # the strand tick above the wing root
    # the wing root where it leaves the liner (cut by the strand-line test above): dark pixels next to the core
    root = (Y < 120) & ndi.binary_dilation(core, iterations=4) & ~core & (xx >= 876) & (xx <= 893) & \
        (yy >= 249) & (yy <= 270)
    wing |= root
    cov, _, _ = ink_coverage(img, r=4, ink_level=12.0)
    wing_d = ndi.binary_dilation(wing, iterations=1) & ~core & (xx >= 870)
    alpha = np.zeros((H, W))
    alpha[core] = 1.0
    # coverage against v16's hair beside the wing (the local-fill coverage reads the thick wing root as grey)
    cov_h = np.clip((214.0 - Y) / (214.0 - 5.0), 0, 1)
    alpha[wing_d] = np.maximum(alpha[wing_d], np.maximum(cov_h[wing_d], np.clip(cov[wing_d] * 1.15, 0, 1)))
    alpha[wing] = np.maximum(alpha[wing], np.maximum(cov_h[wing], np.clip(cov[wing] * 1.15, 0, 1)))
    col = img.copy()
    # wing pixels carry ink colour (their coverage is the alpha), so no cream from v16's hair comes along
    wsel = wing_d | wing
    col[wsel] = np.asarray(V14_INK)
    # feather the core edge on skin by 1 px (skin to skin, invisible) except where it meets the wing
    edge = core & ~ndi.binary_erosion(core, iterations=1)
    skinlike = (r - g > 35) & (Y > 90)
    alpha[edge & skinlike] = 0.6
    return np.dstack([col, alpha])


def place(layer, mirror=False):
    """Move the v16 layer by SHIFT (whole pixels) and optionally mirror about x = 799.5."""
    out = np.zeros_like(layer)
    dx, dy = SHIFT
    out[dy:, dx:] = layer[:-dy, :-dx]
    if mirror:
        # crop region x 780..930 -> mirrored to 669..819; mirror the whole row range safely
        m = np.zeros_like(out)
        xs = np.arange(out.shape[1])
        src = MIRROR_C - xs
        ok = (src >= 0) & (src < out.shape[1])
        m[:, xs[ok]] = out[:, src[ok]]
        out = m
    return out


def layers():
    L16 = eye_layer_v16()
    R = place(L16, False)
    Lm = place(L16, True)
    return R, Lm


if __name__ == '__main__':
    from PIL import Image
    R, Lm = layers()
    for nm, l in (('R', R), ('L', Lm)):
        ys, xs = np.nonzero(l[..., 3] > 0)
        print(nm, 'bbox', xs.min(), ys.min(), xs.max(), ys.max(), 'px', int((l[..., 3] > 0).sum()))
    a = np.clip(R[..., 3] + Lm[..., 3], 0, 1)
    vis = np.zeros(R.shape[:2] + (3,))
    vis[:] = 128
    comp = vis * (1 - a[..., None]) + (R[..., :3] * R[..., 3:] + Lm[..., :3] * Lm[..., 3:]) / np.maximum(a[..., None], 1e-6) * a[..., None]
    out = os.path.join(F17, 'A', 'look', 'eye_layers.png')
    Image.fromarray(np.clip(comp[230:300, 680:920], 0, 255).astype(np.uint8)).resize((240 * 4, 70 * 4), Image.NEAREST).save(out)
    print(out)
