"""s1_warp.py - candidate C stage 1: trim the crown dome of v15face r1 (DECISIONS V1/V-1, measured on 7570699c).
Content moves DOWN by D(y): D = D0 for y <= YA, smoothstep to 0 at y = YB (brow tops), 0 below.
Target: crown 70 -> 94 (cap 0.45 IOD above a visor top at ~143). Outputs C/work/s1_{kind}.png and labels.
"""
import os, sys
import cv2
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl

D0, YA, YB = 24.0, 118.0, 232.0
WORK = os.path.join(cl.F17, 'C', 'work')


def field():
    y = np.arange(cl.H, dtype=np.float64)
    t = np.clip((y - YA) / (YB - YA), 0, 1)
    return D0 * (1 - (3 * t * t - 2 * t ** 3))


def fwd_y(y):
    """forward map of a source y (r1) to the target y (inverse of the sampling field, by iteration)."""
    y = np.asarray(y, float)
    yt = y.copy()
    for _ in range(30):
        yt = y + np.interp(yt, np.arange(cl.H), field())
    return yt


def warp(img, nearest=False):
    D = field()
    yy, xx = np.mgrid[0:cl.H, 0:cl.W].astype(np.float32)
    mapy = (yy - D[:, None]).astype(np.float32)
    if nearest:
        return cv2.remap(img, xx, mapy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
    out = np.zeros_like(img)
    for c in range(3):
        ch = img[..., c].astype(np.float32)
        w = cv2.remap(ch, xx, mapy, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
        lo = cv2.remap(cv2.erode(ch, np.ones((3, 3))), xx, mapy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
        hi = cv2.remap(cv2.dilate(ch, np.ones((3, 3))), xx, mapy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
        out[..., c] = np.clip(w, lo, hi)
    return out


if __name__ == '__main__':
    os.makedirs(WORK, exist_ok=True)
    for kind in ('clothed', 'bare'):
        img = cl.load_rgb(cl.V15[('r1', kind)]).astype(np.float32)
        out = warp(img)
        out[int(YB) + 1:] = img[int(YB) + 1:]
        cl.save_rgb(os.path.join(WORK, 's1_%s.png' % kind), out)
        lab = np.asarray(Image.open(os.path.join(cl.F17, 'maps', 'r1_%s_labels.png' % kind)))
        lw = warp(lab, nearest=True)
        lw[int(YB) + 1:] = lab[int(YB) + 1:]
        Image.fromarray(lw).save(os.path.join(WORK, 's1_%s_labels.png' % kind))
        print(kind, 'done')
