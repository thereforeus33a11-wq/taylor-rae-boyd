"""make_masks_r2.py - hand-made masks for the front definition layer, fix round 2.

Writes fix16/defs/front/masks/ (r1 files that are unchanged are rewritten identically):
  protect_strand_L.png       as r1 (the hair strand tip over the image-left shoulder; --protect).
  clip_cleft_bare.png        figure body mask OR the cleft junction box (cleft into the thigh-gap arch).
  clip_ankL_<kind>.png       skin OR the image-left ankle junction box (stroke crosses the rim band into
                             the outline core).
  clip_ankR_<kind>.png       (skin OR the image-right ankle junction box) AND y <= 2280: the stroke
                             splits off the outline at y 2279-2280 and nothing is painted on the
                             outline's inner anti-aliased edge below the split.
  clip_hipV_clothed.png      clothed hip V: skin OR the waistband junction (skin-coloured transition
                             and dark outline pixels within 3 px of skin, B <= R + 5, inside a small box,
                             rows <= 1024 left / <= 1013 right), so the stroke ends INSIDE the black
                             waistband line and never reaches the denim (r1 defect: 3 brown px on denim).
  allow_<kind>.png           union of the junction boxes (gate.py --allow-ink, check E).
  body_<kind>.png            figure body mask, with the denim pixels below the waistband outline removed
                             in the two junction zones (B > R + 5) - the r1 leak.
  mons_cov_bare.png          16-bit coverage map for ONE continuous soft U-shaped mons tone under the
                             cleft top (x 777-823, lowest point (800, 1141)), gaussian sigma 4 px on
                             both sides, ends faded to 0.
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FRONT = os.path.abspath(os.path.join(HERE, '..'))
T = os.path.abspath(os.path.join(FRONT, '..', '..', '..'))
sys.path.insert(0, os.path.join(T, 'fix16', 'defs', 'tools'))
sys.path.insert(0, HERE)
import deflib as dl  # noqa: E402
from make_masks_r1 import strand_mask  # noqa: E402

OUT = os.path.join(FRONT, 'masks')
os.makedirs(OUT, exist_ok=True)
H, W = 2528, 1696

# junction boxes, (x0, y0, x1, y1) inclusive
BOX = {
    'cleft': (796, 1169, 801, 1174),
    'ankR': (997, 2276, 1002, 2280),
    'ankL': (605, 2276, 618, 2291),
}
# clothed waistband junctions for the hip V ends: box and last allowed row
WAIST = {'L': ((695, 1018, 706, 1024), 1024), 'R': ((900, 1007, 910, 1013), 1013)}


def save(m, name):
    Image.fromarray((np.asarray(m).astype(np.uint8) * 255)).save(os.path.join(OUT, name))


def box_mask(b):
    m = np.zeros((H, W), bool)
    x0, y0, x1, y1 = b
    m[y0:y1 + 1, x0:x1 + 1] = True
    return m


def waist_junction(rgb, skin):
    a = rgb.astype(np.int32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    near = cv2.dilate(skin.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    ok = near & (B <= R + 5)
    m = np.zeros((H, W), bool)
    for side, (b, ymax) in WAIST.items():
        bm = box_mask(b)
        bm[ymax + 1:, :] = False
        m |= bm & ok
    return m


def mons_map():
    """One continuous concave-up U under the cleft top. Coverage = env(t) * gauss(d, sigma 4)."""
    y0, y1, x0, x1 = 1105, 1175, 755, 846
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    P = [[777.0, 1131.0], [784.0, 1136.4], [791.0, 1139.6], [800.0, 1141.0], [809.0, 1139.6],
         [816.0, 1136.4], [823.0, 1131.0]]
    C, s = dl.curve_points(dict(points=P, curve='spline'))
    C = np.asarray(C, float)
    s = np.asarray(s, float)
    d2 = (xx[..., None] - C[None, None, :, 0]) ** 2 + (yy[..., None] - C[None, None, :, 1]) ** 2
    j = np.argmin(d2, -1)
    dist = np.sqrt(np.take_along_axis(d2, j[..., None], -1)[..., 0])
    f = np.exp(-0.5 * (dist / 4.0) ** 2)
    t = s[j]
    Ls = s[-1]
    e = np.clip(np.minimum(t, Ls - t) / 13.0, 0, 1)
    env = e * e * (3 - 2 * e)
    cov = np.zeros((H, W), np.float64)
    cov[y0:y1, x0:x1] = env * f
    return cov


def main():
    bare = dl.load_rgb(os.path.join(T, 'fix14', 'front', 'bare_v14.png'))
    clo = dl.load_rgb(os.path.join(T, 'fix14', 'front', 'clothed_v14.png'))
    st = strand_mask(bare) | strand_mask(clo)
    save(st, 'protect_strand_L.png')
    for kind, rgb in (('bare', bare), ('clothed', clo)):
        fm = dl.figure_masks(rgb)
        skin = fm['skin']
        allow = np.zeros((H, W), bool)
        if kind == 'bare':
            b = box_mask(BOX['cleft'])
            allow |= b
            save(fm['body'] | b, 'clip_cleft_bare.png')
        bL = box_mask(BOX['ankL'])
        allow |= bL
        save(skin | bL, f'clip_ankL_{kind}.png')
        bR = box_mask(BOX['ankR'])
        allow |= bR
        cR = skin | bR
        cR[2281:, :] = False
        cR[:, :990] = (skin | bR)[:, :990]          # only the ankle zone is row-limited
        cR[2281:, :990] = skin[2281:, :990]
        save(cR, f'clip_ankR_{kind}.png')
        body = fm['body'].copy()
        if kind == 'clothed':
            j = waist_junction(rgb, skin)
            allow |= j
            save(skin | j, 'clip_hipV_clothed.png')
            a = rgb.astype(np.int32)
            den = a[..., 2] > a[..., 0] + 5
            for side, (b, ymax) in WAIST.items():
                x0, y0, x1, y1 = b
                z = np.zeros((H, W), bool)
                z[ymax + 1:ymax + 12, x0 - 4:x1 + 5] = True
                body &= ~(z & den)
            print('clothed waist junction px', int(j.sum()))
        save(allow, f'allow_{kind}.png')
        save(body, f'body_{kind}.png')
    cov = mons_map()
    Image.fromarray(np.rint(cov * 65535).astype(np.uint16)).save(os.path.join(OUT, 'mons_cov_bare.png'))
    print('mons cov max', round(cov.max(), 3), 'px>0.05', int((cov > 0.05).sum()))
    print('written to', OUT)


if __name__ == '__main__':
    main()
