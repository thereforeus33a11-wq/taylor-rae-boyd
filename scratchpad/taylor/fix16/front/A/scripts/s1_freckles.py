"""Step 1: find v14's freckle dots on the face, keep each dot as an exact
pixel patch (its darkening relative to the local skin), and make a
freckle-free copy of the face skin (dots replaced by the local skin colour).

Output (work/): dots_<v>.npz (patches), nofreck_<v>.png, dots_<v>_zoom.png
"""
import sys
import json
import numpy as np
import cv2
from scipy import ndimage as ndi
from common import *

# Region that can hold face freckles (cheeks + nose), image coords.
FRECK_ZONE = [(700, 276), (905, 270), (905, 360), (700, 360)]


def skin_bg(a, k=11):
    u8 = np.clip(a, 0, 255).astype(np.uint8)
    return np.stack([cv2.medianBlur(np.ascontiguousarray(u8[..., c]), k) for c in range(3)], -1).astype(np.float32)


def find_dots(a):
    Y = luma(a)
    bg = skin_bg(a, 11)
    bY = luma(bg)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    bR, bG, bB = bg[..., 0], bg[..., 1], bg[..., 2]
    zone = poly_mask(Y.shape, FRECK_ZONE) > 0
    skin_b = (bR - bG >= 30) & (bR >= 150) & (bY >= 110)
    # skin or freckle colour (not hair, not ink, not eye)
    skinish = (R - G >= 30) & (R - B >= 40) & (Y >= 55)
    near_other = ndi.binary_dilation(~skinish, iterations=3)
    diff = bY - Y
    # strokes (nose line, nostril dash, mouth, lid lines): larger dark marks
    dark = (Y < 120)
    sl_, sn_ = ndi.label(dark, structure=np.ones((3, 3)))
    big = np.zeros_like(dark)
    for i, sl in enumerate(ndi.find_objects(sl_)):
        mm = sl_[sl] == i + 1
        ar = int(mm.sum())
        el = 1.0
        if ar >= 4:
            yy_, xx_ = np.nonzero(mm)
            ev = np.linalg.eigvalsh(np.cov(np.stack([xx_, yy_]).astype(float)) + 1e-3 * np.eye(2))
            el = float(np.sqrt(ev[1] / ev[0]))
        if ar > 45 or (ar > 8 and el > 3.0):
            big[sl] |= mm
    near_stroke = ndi.binary_dilation(big, iterations=2)
    cand = zone & skin_b & skinish & ~near_other & ~near_stroke & (diff >= 6)
    lab, n = ndi.label(cand, structure=np.ones((3, 3)))
    dots = []
    keep = np.zeros_like(cand)
    for i, sl in enumerate(ndi.find_objects(lab)):
        m = lab[sl] == i + 1
        area = int(m.sum())
        hgt, wid = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if area > 40 or max(hgt, wid) > 9:
            continue
        d = diff[sl][m]
        if d.max() < 10:
            continue
        yy, xx = np.nonzero(m)
        if area >= 4:
            ev = np.linalg.eigvalsh(np.cov(np.stack([xx, yy]).astype(float)) + 1e-3 * np.eye(2))
            if np.sqrt(ev[1] / ev[0]) > 2.6:
                continue
        dots.append(dict(x=float(xx.mean() + sl[1].start), y=float(yy.mean() + sl[0].start),
                         area=area, peak=float(d.max()), mean=float(d.mean())))
        keep[sl] |= m
    return dots, keep, bg


def main(v):
    a = load(V14[v])
    dots, dm, bg = find_dots(a)
    # dot footprint: the dot pixels plus a 1 px soft ring (anti-aliasing)
    foot = ndi.binary_dilation(dm, iterations=1)
    # local skin without the dots: harmonic fill of the footprint
    clean = harmonic_fill(a, foot, iters=150)
    # patch = ratio of the original to the clean skin (per channel), so a dot
    # can be laid on new skin with its exact contrast
    ratio = np.where(foot[..., None], a / np.maximum(clean, 1.0), 1.0)
    np.savez_compressed(f'{WORK}/dots_{v}.npz', foot=foot, ratio=ratio.astype(np.float32),
                        orig=a[..., :].astype(np.float32) * foot[..., None])
    with open(f'{WORK}/dots_{v}.json', 'w') as f:
        json.dump(dots, f, indent=0)
    save(clean, f'{WORK}/nofreck_{v}.png')
    vis = a.copy()
    vis[foot] = vis[foot] * 0.3 + np.array([0, 255, 0]) * 0.7
    zoom(vis, (700, 270, 910, 362), 4, f'{WORK}/dots_{v}_zoom.png')
    zoom(clean, (700, 270, 910, 362), 4, f'{WORK}/nofreck_{v}_zoom.png')
    print(v, 'dots', len(dots), 'footprint px', int(foot.sum()))


if __name__ == '__main__':
    for v in (sys.argv[1:] or ['clothed', 'bare']):
        main(v)
