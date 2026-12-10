"""make_masks_r1.py - hand-made masks for the front definition layer, fix round 1.

Writes fix16/defs/front/masks/:
  protect_strand_L.png      the tip of the blonde hair strand hanging over the image-left shoulder
                            (x 654-668, y 436-472, colour test + 1 px dilation). Passed as --protect to
                            defline and gate, so the outer collarbone passes BEHIND the hair.
  allow_<kind>.png          junction boxes where a line tucks into a thin outline that the figure
                            'body' mask misses (cleft into the thigh-gap arch; both outer ankle strokes
                            into the leg outline). Passed to gate.py --allow-ink (check E).
  clip_<feature>_<kind>.png figure body mask (deflib.figure_masks) OR the junction box, used as the
                            'clip' of that one stroke.
  mons_cov_bare.png         16-bit coverage map for the two soft mons arcs (shade 'map'): a curved band,
                            sharp on the lower edge, soft upward into the mound, strength fading to 0 over
                            the last ~6 px at both ends.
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
import deflib as dl  # noqa: E402

OUT = os.path.join(FRONT, 'masks')
os.makedirs(OUT, exist_ok=True)
H, W = 2528, 1696

# junction boxes, (x0, y0, x1, y1) inclusive
BOX = {
    'cleft': (796, 1169, 801, 1174),   # cleft bottom into the thigh-gap arch outline (core y 1173-1174)
    'ankR': (996, 2276, 1001, 2295),   # image-right outer ankle: stroke grows out of the outline (core x 1000-1003)
    'ankL': (605, 2276, 618, 2291),    # image-left outer ankle: stroke crosses the rim band into the outline core
}
USE = {'bare': ('cleft', 'ankR', 'ankL'), 'clothed': ('ankR', 'ankL')}


def save(m, name):
    Image.fromarray((m.astype(np.uint8) * 255)).save(os.path.join(OUT, name))


def box_mask(b):
    m = np.zeros((H, W), bool)
    x0, y0, x1, y1 = b
    m[y0:y1 + 1, x0:x1 + 1] = True
    return m


def strand_mask(rgb):
    a = rgb.astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    L = dl.luma(a)
    m = np.zeros((H, W), bool)
    x0, y0, x1, y1 = 654, 436, 668, 472
    sub = (R < 200) & (G / np.maximum(R, 1) > 0.80) & (L > 130) & (L < 205)
    m[y0:y1 + 1, x0:x1 + 1] = sub[y0:y1 + 1, x0:x1 + 1]
    # keep only the component(s) touching the hair above (the strand), drop stray skin pixels
    from scipy import ndimage as ndi
    lab, n = ndi.label(m)
    keep = np.zeros(n + 1, bool)
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if ys.min() <= 446 and len(ys) >= 20:
            keep[i] = True
    m = keep[lab]
    m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    # the light hair fringe the strand hangs from (rows 436-449) is already non-skin; include its
    # bottom edge in the box so nothing can creep along the hair edge
    return m


def mons_map():
    """Two concave-up arcs meeting under the cleft top. Coverage = env(t) * f(d)."""
    yy, xx = np.mgrid[1110:1160, 760:840].astype(np.float64)
    cov = np.zeros((H, W), np.float64)
    for P in ([[771.5, 1127.0], [780.5, 1135.2], [789.5, 1140.0], [797.0, 1141.6]],
              [[828.5, 1127.0], [819.5, 1135.2], [810.5, 1140.0], [803.0, 1141.6]]):
        C, s = dl.curve_points(dict(points=P, curve='spline'))
        C = np.asarray(C, float)
        s = np.asarray(s, float)
        # nearest curve point per pixel
        d2 = (xx[..., None] - C[None, None, :, 0]) ** 2 + (yy[..., None] - C[None, None, :, 1]) ** 2
        j = np.argmin(d2, -1)
        dist = np.sqrt(np.take_along_axis(d2, j[..., None], -1)[..., 0])
        # side: positive below the curve (lower edge), negative above (into the mound)
        T = np.gradient(C, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        N = np.c_[-T[:, 1], T[:, 0]]
        N[N[:, 1] < 0] *= -1          # normal pointing down (+y)
        dx = xx - C[j, 0]
        dy = yy - C[j, 1]
        side = dx * N[j, 0] + dy * N[j, 1]
        sd = np.sign(side) * dist
        f = np.where(sd >= 0, np.exp(-(np.maximum(sd - 0.4, 0) / 2.0) ** 2),
                     np.exp(-(np.maximum(-sd - 0.4, 0) / 5.5) ** 2))
        t = s[j]
        Ls = s[-1]
        e = np.clip(np.minimum(t, Ls - t) / 9.0, 0, 1)
        env = e * e * (3 - 2 * e)
        # beyond the ends the nearest point is the end point: env there is 0 already
        cov[1110:1160, 760:840] = np.maximum(cov[1110:1160, 760:840], env * f)
    return cov


def main():
    bare = dl.load_rgb(os.path.join(T, 'fix14', 'front', 'bare_v14.png'))
    clo = dl.load_rgb(os.path.join(T, 'fix14', 'front', 'clothed_v14.png'))
    st = strand_mask(bare)
    st_c = strand_mask(clo)
    print('strand px bare', int(st.sum()), 'clothed', int(st_c.sum()), 'diff', int((st ^ st_c).sum()))
    save(st | st_c, 'protect_strand_L.png')
    for kind, rgb in (('bare', bare), ('clothed', clo)):
        fm = dl.figure_masks(rgb)
        allow = np.zeros((H, W), bool)
        for f in USE[kind]:
            b = box_mask(BOX[f])
            allow |= b
            save(fm['body'] | b, f'clip_{f}_{kind}.png')
        save(allow, f'allow_{kind}.png')
        save(fm['body'], f'body_{kind}.png')
    cov = mons_map()
    Image.fromarray(np.rint(cov * 65535).astype(np.uint16)).save(os.path.join(OUT, 'mons_cov_bare.png'))
    print('mons cov max', cov.max(), 'px>0.05', int((cov > 0.05).sum()))
    print('written to', OUT)


if __name__ == '__main__':
    main()
