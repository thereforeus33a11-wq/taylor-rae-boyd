#!/usr/bin/env python3
"""make_mask.py - build measure/allowed_mask.png for the front-face job.

White = pixels that may change (head, neck, the hair framing them, and the
background the head silhouette may move over while it is straightened).
Black = must stay pixel-identical to v14.

How it is built (both v14 clothed and bare are used, union):
1. Head foreground: non-background pixels above the shoulder line P
   (P runs just above the shoulder/shirt outline and just below the hair
   bottoms, then down the neck to the collarbone notch).
2. Movement allowance: the union of that silhouette rotated by -7..+7 deg
   about (800,400) and (800,440), and sheared by -7..+7 deg about y=440
   (hair top moves sideways, hair bottom stays), then dilated by 6 px,
   holes filled, plus the convex hull of the part above y=260 (so the
   background inside the ahoge curve may change too).
3. Clipped to above P again, then the neck polygon is added.
Nothing below P can change: shirt, collar trim, shoulders, arms, body.

Usage: python make_mask.py [--out ../measure/allowed_mask.png] [--overlay out.png]
"""
import argparse
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
C14 = os.path.join(ROOT, 'fix14', 'front', 'clothed_v14.png')
B14 = os.path.join(ROOT, 'fix14', 'front', 'bare_v14.png')
BG = 201.4
AXIS = 800.0

# Shoulder line P (left to right). Allowed region is ABOVE it.
# x <= 636: just above the left shoulder outline (y 438-443).
# 650-745: just below the hair-bottom line (y 449-451) over the trapezius.
# 750-850: the neck, down to the collarbone notch (800, 483), above the
#          collarbone lines.
# 855-930: below the right hair-bottom line (y 447-450).
# >= 934: just above the right shoulder outline (y 438-444).
P = [(500, 435), (636, 435), (646, 438), (664, 454), (724, 454), (746, 446),
     (751, 448), (753, 462), (768, 474), (786, 482), (800, 485), (814, 482),
     (832, 474), (847, 462), (849, 448), (854, 446), (880, 454), (926, 452),
     (933, 436), (1100, 436)]


def above_P(shape):
    H, W = shape
    poly = [(0, 0), (W - 1, 0)] + [(W - 1, P[-1][1])] + P[::-1] + [(0, P[0][1])]
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    return np.asarray(m) > 0


def fg_mask(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float64)
    f = np.abs(a - BG).max(-1) > 7
    f = ndi.binary_opening(f, iterations=1) | (np.abs(a - BG).max(-1) > 20)
    return f


def warp_union(m, H, W):
    out = m.copy()
    m8 = m.astype(np.uint8) * 255
    for piv in ((AXIS, 400.0), (AXIS, 440.0)):
        for ang in np.arange(-7.0, 7.01, 0.5):
            M = cv2.getRotationMatrix2D(piv, ang, 1.0)
            r = cv2.warpAffine(m8, M, (W, H), flags=cv2.INTER_NEAREST)
            out |= r > 0
    for ang in np.arange(-7.0, 7.01, 0.5):
        k = np.tan(np.deg2rad(ang))
        M = np.float32([[1, -k, k * 440.0], [0, 1, 0]])   # x' = x + k*(440-y)
        r = cv2.warpAffine(m8, M, (W, H), flags=cv2.INTER_NEAREST)
        out |= r > 0
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(HERE, '..', 'measure', 'allowed_mask.png'))
    ap.add_argument('--overlay', default=os.path.join(HERE, '..', 'measure', 'allowed_mask_overlay.png'))
    a = ap.parse_args()
    c = np.asarray(Image.open(C14).convert('RGB'))
    H, W = c.shape[:2]
    ab = above_P((H, W))
    zone = np.zeros((H, W), bool)
    zone[:, 520:1080] = True
    head = (fg_mask(C14) | fg_mask(B14)) & ab & zone
    # drop specks of noise
    lab, n = ndi.label(head)
    sizes = ndi.sum(head, lab, range(1, n + 1))
    head = np.isin(lab, 1 + np.nonzero(sizes >= 50)[0])
    head = ndi.binary_fill_holes(head)
    mv = warp_union(head, H, W)
    mv = ndi.binary_dilation(mv, iterations=6)
    mv = ndi.binary_fill_holes(mv)          # e.g. the gap inside the ahoge loop
    # the background inside the ahoge curve: convex hull of the top part
    ys, xs = np.nonzero(mv[:260])
    hull = cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32))
    top = np.zeros((H, W), np.uint8)
    cv2.fillPoly(top, [hull], 1)
    top[260:] = 0
    mv |= top > 0
    allowed = mv & ab
    Image.fromarray((allowed * 255).astype(np.uint8)).save(a.out)
    ys, xs = np.nonzero(allowed)
    print('allowed px %d, bbox x %d-%d y %d-%d' % (allowed.sum(), xs.min(), xs.max(), ys.min(), ys.max()))
    # overlay for checking: allowed area tinted, P drawn
    for path, tag in ((C14, 'clothed'), (B14, 'bare')):
        im = np.asarray(Image.open(path).convert('RGB')).astype(np.float64)
        y1 = 620
        crop = im[:y1, 480:1120].copy()
        al = allowed[:y1, 480:1120]
        crop[al] = crop[al] * 0.6 + np.array([0, 255, 120]) * 0.4
        edge = al ^ ndi.binary_erosion(al)
        crop[edge] = (255, 0, 255)
        o = Image.fromarray(crop.astype(np.uint8)).resize((640 * 2, y1 * 2), Image.NEAREST)
        d = ImageDraw.Draw(o)
        d.line([((x - 480) * 2, y * 2) for x, y in P], fill=(255, 0, 0), width=1)
        d.line([((AXIS - 480) * 2, 0), ((AXIS - 480) * 2, y1 * 2)], fill=(0, 0, 255), width=1)
        o.save(a.overlay.replace('.png', '_%s.png' % tag))


if __name__ == '__main__':
    main()
