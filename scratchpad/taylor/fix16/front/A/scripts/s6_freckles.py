"""Step 6: put back the freckle dots the straightening cut off.

The new image-right face edge (the mirror of the image-left edge) comes in by
up to 14 px on the outer cheek, and the nose moved. 11 of v14's own dots were
lost there (they now sit outside the face, or were cleared with the old
nose). Each lost dot is taken from v14 (its own footprint, as a colour ratio
to the skin around it) and put back by a whole-pixel move (no resampling):
  - outer-cheek dots keep their distance to the face edge (moved in by the
    edge's own shift at that height);
  - dots by the old nose move with the nose (same rotation and shift).
A dot may move up to 6 px more to stay 4 px clear of non-skin and 2 px clear
of other dots. Dots are never mirrored. The same dots go into both images.

Input: work/nm_bare.png, work/vis_clothed.png. Output: work/fr_<v>.png.
"""
import json
import os
import sys
import numpy as np
from scipy import ndimage as ndi
from common import *

sys.path.insert(0, os.path.join(FRONT, 'tools'))
import qgate  # noqa: E402

LM = json.load(open(os.path.join(FRONT, 'measure', 'v14_landmarks.json')))
NOSE_TIP, NOSE_TIP_NEW, NOSE_ROT = (789.5, 329.5), (799.0, 329.5), 4.99


def edge_x(pts, y):
    p = np.array(pts, float)
    return float(np.interp(y, p[:, 1], p[:, 0]))


def lost_dots(v14, cand):
    d0 = qgate.freckles(v14)['dots']
    d1 = qgate.freckles(cand)['dots']
    P1 = np.array([[d['x'], d['y']] for d in d1])
    return [d for d in d0 if np.hypot(P1[:, 0] - d['x'], P1[:, 1] - d['y']).min() > 2]


def footprint(v14, d):
    """The dot's own pixels in v14: pixels darker than the local skin
    (11 px median) by >= 6, connected to the dot centre."""
    x, y = int(round(d['x'])), int(round(d['y']))
    x0, y0 = x - 12, y - 12
    sub = v14[y0:y + 13, x0:x + 13]
    bg = np.stack([ndi.median_filter(sub[..., c], 11) for c in range(3)], -1)
    diff = luma(bg) - luma(sub)
    lab, n = ndi.label(diff >= 6, structure=np.ones((3, 3)))
    cy, cx = d['y'] - y0, d['x'] - x0
    best, bd = 0, 9.0
    for i in range(1, n + 1):
        yy, xx = np.nonzero(lab == i)
        dd = np.hypot(yy - cy, xx - cx).min()
        if dd < bd:
            best, bd = i, dd
    m = lab == best
    ring = ndi.binary_dilation(m, iterations=1)
    r = np.where(ring[..., None], np.clip(sub / np.maximum(bg, 1), 0, 1.0), 1.0)
    ys, xs = np.nonzero(ring)
    return r, ys + y0, xs + x0, m


def target_offset(d):
    x, y = d['x'], d['y']
    if x > 850:          # outer image-right cheek: keep the distance to the edge
        old = edge_x(LM['face_R'], y)
        new = 1600.0 - edge_x(LM['face_L'], y)
        return int(np.round(new - old)), 0
    Mn = rot_M(NOSE_ROT, NOSE_TIP[0], NOSE_TIP[1], NOSE_TIP_NEW[0] - NOSE_TIP[0], NOSE_TIP_NEW[1] - NOSE_TIP[1])
    q = apply_pt(Mn, (x, y))
    return int(np.round(q[0] - x)), int(np.round(q[1] - y))


def ok_at(img, ys, xs, used):
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    Y = luma(img)
    y0, y1, x0, x1 = ys.min() - 4, ys.max() + 5, xs.min() - 4, xs.max() + 5
    sk = (R - G >= 40) & (R - B >= 55) & (Y >= 60)
    if not sk[y0:y1, x0:x1].all():
        return False
    bg = ndi.median_filter(Y[y0 - 6:y1 + 6, x0 - 6:x1 + 6], 11)[6:-6, 6:-6]
    dark = (bg - Y[y0:y1, x0:x1]) >= 8
    # no other dot within 2 px of the footprint
    fm = np.zeros((y1 - y0, x1 - x0), bool)
    fm[ys - y0, xs - x0] = True
    zone = ndi.binary_dilation(fm, iterations=2)
    if (dark & zone).any() or used[y0:y1, x0:x1][zone].any():
        return False
    return True


def main():
    v14 = load(V14['bare'])
    base = {'bare': load(f'{WORK}/nm_bare.png'), 'clothed': load(f'{WORK}/vis_clothed.png')}
    lost = lost_dots(v14, base['bare'])
    used = np.zeros(v14.shape[:2], bool)
    out = {k: v.copy() for k, v in base.items()}
    log = []
    nudges = [(0, 0)] + [(dx, dy) for r in range(1, 7) for dx in range(-r, r + 1) for dy in range(-r, r + 1)
                         if max(abs(dx), abs(dy)) == r]
    for d in sorted(lost, key=lambda d: -d['contrast']):
        r, ys, xs, m = footprint(v14, d)
        ox, oy = target_offset(d)
        if d['x'] > 850:
            ox -= 1
        placed = None
        for nx, ny in nudges:
            if d['x'] > 850 and nx > 0:
                continue
            ty, tx = ys + oy + ny, xs + ox + nx
            if ok_at(out['bare'], ty, tx, used):
                placed = (ox + nx, oy + ny)
                break
        if placed is None:
            log.append(dict(src=[round(d['x'], 1), round(d['y'], 1)], placed=None))
            continue
        ty, tx = ys + placed[1], xs + placed[0]
        rr = r[ys - (int(round(d['y'])) - 12), xs - (int(round(d['x'])) - 12)]
        for k in out:
            out[k][ty, tx] = out[k][ty, tx] * rr
        used[ty, tx] = True
        log.append(dict(src=[round(d['x'], 1), round(d['y'], 1)], move=list(placed),
                        dst=[round(d['x'] + placed[0], 1), round(d['y'] + placed[1], 1)],
                        contrast_v14=round(d['contrast'], 1)))
    for k in out:
        save(out[k], f'{WORK}/fr_{k}.png')
    json.dump(log, open(f'{WORK}/freckles_moved.json', 'w'), indent=1)
    for l in log:
        print(l)


if __name__ == '__main__':
    main()
