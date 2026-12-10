"""s1_warp.py - stage 1: lower the crown/visor zone of v15face r1 (DECISIONS V1, measured on 7570699c).

Vertical shift field D(y) (content moves DOWN by D): D = 20 px for y <= 150, smooth ramp to 0 at y = 212,
0 below (face, eyes and everything under the new visor's bottom edge stay put). Same field for clothed and bare,
and for the r1 label map (nearest). Output: work/s1_{kind}.png, work/s1_{kind}_labels.png
Measured target (7570699c scaled by IOD 108/140 about the eye line): crown y ~90 (r1: 70), visor top at the axis
~138 (r1: 118), visor bottom ~205 (r1: 186-195).
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dr

D0, YA, YB = 20.0, 150.0, 212.0
WORK = os.path.join(dr.F17, 'B2', 'work')


def field():
    y = np.arange(dr.H, dtype=np.float64)
    t = np.clip((y - YA) / (YB - YA), 0, 1)
    s = 1 - (3 * t * t - 2 * t * t * t)
    return D0 * s


def warp(img, nearest=False):
    D = field()
    yy, xx = np.mgrid[0:dr.H, 0:dr.W].astype(np.float32)
    mapy = (yy - D[:, None]).astype(np.float32)
    mapx = xx
    if nearest:
        return cv2.remap(img, mapx, mapy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
    out = np.zeros_like(img)
    for c in range(3):
        ch = img[..., c].astype(np.float32)
        # 4x-supersampled-quality resample: Lanczos clamped to the local 3x3 range (no ringing)
        w = cv2.remap(ch, mapx, mapy, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
        lo = cv2.remap(cv2.erode(ch, np.ones((3, 3))), mapx, mapy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
        hi = cv2.remap(cv2.dilate(ch, np.ones((3, 3))), mapx, mapy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
        out[..., c] = np.clip(w, lo, hi)
    return out


if __name__ == '__main__':
    os.makedirs(WORK, exist_ok=True)
    for kind in ('clothed', 'bare'):
        img = dr.load_rgb(dr.V15[('r1', kind)]).astype(np.float32)
        out = warp(img)
        # rows below YB are untouched exactly
        out[int(YB) + 1:] = img[int(YB) + 1:]
        dr.save_rgb(os.path.join(WORK, 's1_%s.png' % kind), out)
        lab = np.asarray(Image.open(os.path.join(dr.F17, 'maps', 'r1_%s_labels.png' % kind)))
        lw = warp(lab, nearest=True)
        Image.fromarray(lw).save(os.path.join(WORK, 's1_%s_labels.png' % kind))
        print(kind, 'done')
