"""nails_build2.py: his bare nails under the black polish (skin_tips_R/_L, z 8/9, drawn only with the polish off), with
an anti-aliased outline drawn from a smoothed nail shape.

Each nail is a component of the polish layer (alpha 200+, luma under 200, 12+ px). Its mask is hole-filled and closed
(5 px ellipse, which also fills the thumb nail's notch), drawn 8x larger and smoothed (Gaussian, sigma --smooth px), and
cut at one half: a smooth outline with no stair steps (the thumb nail's notch is first closed with a 7 px ellipse, the drip under its tip
opened away, and its shape smoothed with --thumb_smooth). At 8x every pixel inside the shape gets a colour: his maroon line
colour within --line px of an edge that faces the background (his silhouette weight) or within --inner px of an edge
that faces his skin (the free edges past the fingertips, 3-4 px deep: --tip_line and --tip_inner), the pale nail plate elsewhere (thumb: his fingertip skin with --plate_white white; the free edges
past the fingertips --tip_white), and a short soft highlight along the thumb nail's top. The 8x picture is averaged
back down, so the edges carry real coverage. Under the nail: the polish layer with its own dark pixels taken out (the
nails and their dark soft edge within 2.5 px); specks under 12 px, its light rim and the faint pixels of the split around the hand are
kept as they are, so nothing outside the nails changes.
usage: python3 nails_build2.py --side R --out ../under/nails"""
import argparse
import json
import os

import cv2
import numpy as np
from PIL import Image

import ulib

ap = argparse.ArgumentParser()
ap.add_argument('--side', required=True, choices=['R', 'L'])
ap.add_argument('--out', required=True)
ap.add_argument('--plate_white', type=float, default=0.45)
ap.add_argument('--tip_white', type=float, default=0.62)
ap.add_argument('--line', type=float, default=1.9, help='outline width on edges that face the background, px')
ap.add_argument('--inner', type=float, default=1.3, help='outline width on edges that face his skin, px')
ap.add_argument('--tip_line', type=float, default=1.5, help='free edges past the fingertips: outline facing the background, px')
ap.add_argument('--tip_inner', type=float, default=1.1, help='free edges past the fingertips: line against the fingertip, px')
ap.add_argument('--smooth', type=float, default=1.1, help='Gaussian sigma of the shape smoothing, px')
ap.add_argument('--thumb_smooth', type=float, default=1.4, help='the same for the thumb nail, px')
a = ap.parse_args()
S = 8
BOX = {'R': (216, 1136, 340, 1296), 'L': (1333, 1136, 1456, 1296)}[a.side]
Z = {'R': 8, 'L': 9}[a.side]
x0, y0, x1, y1 = BOX
L = ulib.Layers()
nm = 'nails_' + a.side
N = L.rgba(nm)
U = L.rgba('skin_upper')
n = N[y0:y1, x0:x1].astype(np.float64)
u = U[y0:y1, x0:x1].astype(np.float64)
h, w = n.shape[:2]
lum = n[..., :3].mean(2)
pol = (n[..., 3] >= 200) & (lum < 200)
cnt, lab, st, cen = cv2.connectedComponentsWithStats(pol.astype(np.uint8), connectivity=8)

# his colours (as nails_build.py)
near = cv2.dilate(pol.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))) > 0
ul = u[..., :3].mean(2)
line_px = near & (u[..., 3] == 255) & (ul < 90) & (u[..., 0] > u[..., 2] + 8)
skin_px = near & (u[..., 3] == 255) & (ul > 150) & (ul < 235)
C_line = np.median(u[line_px][:, :3], 0)
C_skin = np.median(u[skin_px][:, :3], 0)
white = np.array([255.0, 246.0, 244.0])
C_plate = C_skin * (1 - a.plate_white) + white * a.plate_white
C_tip = C_skin * (1 - a.tip_white) + white * a.tip_white
C_shine = C_skin * 0.15 + white * 0.85

# what is under the polish (every other part of his, dressed): background there means a silhouette edge
names = [x for x in L.built() if x != nm]
under_rgb, under_a = ulib.composite(L, names, box=BOX)
is_bg = (np.abs(under_rgb - L.bg).max(2) < 30) | (under_a < 0.5)
is_bg_hi = cv2.resize(is_bg.astype(np.uint8), (w * S, h * S), interpolation=cv2.INTER_NEAREST) > 0

ell5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
prem = np.zeros((h * S, w * S, 3))      # premultiplied colour at 8x
cov = np.zeros((h * S, w * S))
nails = []
nailpx = np.zeros_like(pol)
for k in range(1, cnt):
    if st[k, cv2.CC_STAT_AREA] < 12:
        continue
    nailpx |= lab == k
    m = (lab == k).astype(np.uint8)
    pad = 4
    m = np.pad(m, pad)
    ff = m.copy()
    mask = np.zeros((ff.shape[0] + 2, ff.shape[1] + 2), np.uint8)
    cv2.floodFill(ff, mask, (0, 0), 1)
    m = m | (1 - ff)                                    # holes filled
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, ell5)
    thumb = cen[k][1] + y0 < 1160
    if thumb:
        # the thumb nail: the notch along its edge closed (7 px ellipse) and the drip under its tip taken off (opening)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    m = m[pad:-pad, pad:-pad]
    hi = cv2.resize(m.astype(np.float32), (w * S, h * S), interpolation=cv2.INTER_NEAREST)
    hi = cv2.GaussianBlur(hi, (0, 0), (a.thumb_smooth if thumb else a.smooth) * S)
    shape = hi > 0.5
    if not shape.any():
        continue
    # distance inside the shape to the nearest outside pixel that is background / that is his skin
    out_bg = (~shape) & is_bg_hi
    out_sk = (~shape) & ~is_bg_hi
    d_bg = cv2.distanceTransform((~out_bg).astype(np.uint8), cv2.DIST_L2, 5) / S
    d_sk = cv2.distanceTransform((~out_sk).astype(np.uint8), cv2.DIST_L2, 5) / S
    lw, li = (a.line, a.inner) if thumb else (a.tip_line, a.tip_inner)
    line = shape & ((d_bg < lw) | (d_sk < li))
    fill = shape & ~line
    col = np.zeros((h * S, w * S, 3))
    col[fill] = C_plate if thumb else C_tip
    if thumb:
        # a short soft highlight just inside the top edge, over the middle half of the nail's length
        ys, xs = np.nonzero(fill)
        xa, xb = xs.min(), xs.max()
        top = np.full(w * S, 10 ** 9)
        for xx in range(xa, xb + 1):
            c = ys[xs == xx]
            if len(c):
                top[xx] = c.min()
        yy, xx = np.mgrid[0:h * S, 0:w * S]
        mid = (xx >= xa + 0.25 * (xb - xa)) & (xx <= xa + 0.75 * (xb - xa))
        band = fill & mid & (yy >= top[None, :]) & (yy < top[None, :] + 1.0 * S)
        col[band] = C_shine
    col[line] = C_line
    prem += col * shape[..., None]
    cov = np.maximum(cov, shape.astype(np.float64))
    nails.append(dict(thumb=bool(thumb), px=int(st[k, cv2.CC_STAT_AREA]), cx=round(float(cen[k][0] + x0), 1),
                      cy=round(float(cen[k][1] + y0), 1)))

# back down to 1x: area average
def down(x):
    return x.reshape(h, S, w, S, *x.shape[2:]).mean((1, 3))
pa = down(prem)
ca = down(cov)

# under the nails: the polish layer without its dark pixels (the polish and its dark soft edge)
dist = cv2.distanceTransform((~nailpx).astype(np.uint8), cv2.DIST_L2, 3)
dark_soft = (n[..., 3] > 0) & (lum < 150) & (dist <= 2.5)
base = n.copy()
base[nailpx | dark_soft] = 0
# nail over base (straight alpha out)
ba = base[..., 3] / 255.0
out_a = ca + ba * (1 - ca)
out_p = pa + base[..., :3] * ba[..., None] * (1 - ca[..., None])
T = np.zeros_like(n)
nz = out_a > 0
T[nz, :3] = out_p[nz] / out_a[nz, None]
T[..., 3] = out_a * 255
T = np.clip(np.round(T), 0, 255).astype(np.uint8)
T[T[..., 3] == 0, :3] = 0

out = np.zeros((L.H, L.W, 4), np.uint8)
out[y0:y1, x0:x1] = T
od = os.path.join(a.out, a.side)
os.makedirs(od, exist_ok=True)
rep = dict(tool='nails_build2.py', box=BOX, nails=nails, args=vars(a),
           dropped_dark_soft_px=int((dark_soft & ~nailpx).sum()), polish_px=int(nailpx.sum()),
           edge_px=int(((ca > 0) & (ca < 1)).sum()),
           colours=dict(line=[round(float(v)) for v in C_line], skin=[round(float(v)) for v in C_skin],
                        plate=[round(float(v)) for v in C_plate], tip=[round(float(v)) for v in C_tip]))
rep['md5'] = ulib.save_rgba(os.path.join(od, 'skin_tips_%s.png' % a.side), out)
c_off, _ = ulib.composite(L, names, extra={'skin_tips_' + a.side: (Z, out)}, box=BOX)
c_on, _ = ulib.composite(L, L.built(), box=BOX)
np.save(os.path.join(od, 'off_crop.npy'), c_off)
d = np.abs(c_off - c_on).max(2)
foot = cv2.dilate(((n[..., 3] > 0)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
rep['changed_outside_polish_px'] = int(((d > 1) & ~foot).sum())
SC = 5
ims = [ulib.up(c_on, SC), ulib.up(c_off, SC)]
w_, h_ = ims[0].size
sh = Image.new('RGB', (2 * w_ + 8, h_), (40, 40, 40))
sh.paste(ims[0], (0, 0)); sh.paste(ims[1], (w_ + 8, 0))
sh.save(os.path.join(od, 'compare_5x.png'))
json.dump(rep, open(os.path.join(od, 'build.json'), 'w'), indent=1)
print(json.dumps(rep))
