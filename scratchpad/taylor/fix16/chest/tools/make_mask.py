#!/usr/bin/env python3
"""make_mask.py - the allowed-change mask for the front chest (fix16 chest).

White = may change, black = must stay pixel-identical to v14. One mask for the
clothed and the bare front (1696x2528). Region: below the collar trim (and so
below the clavicles and the tan neck V), above the upper ribs (y 676), between
the torso side contours (their ink excluded), sleeves excluded. Never the head,
neck or hair. Mirror-symmetric about x = 800.
Writes measure/allowed_mask.png and measure/allowed_mask_overlay_{bare,clothed}.png
Usage: python make_mask.py
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import MEASURE, v14, load, lum  # noqa: E402

W, H = 1696, 2528
Y_TOP_MIN = 505        # nothing above this row (clavicles at 446-490, tan neck V tip 530 at x 800)
Y_BOT = 676            # upper ribs: cast shadow under the new fold (651) + ~14 px
COLLAR_MARGIN = 5      # px below the collar trim's lower ink edge
CONTOUR_MARGIN = 2     # px kept clear of the torso side contour ink


def main():
    c = load(v14('front', 'clothed'))
    b = load(v14('front', 'bare'))
    Lc, Lb = lum(c), lum(b)
    red = (c[..., 0] > 140) & (c[..., 1] < 95) & (c[..., 2] < 95)
    m = np.zeros((H, W), bool)
    # collar lower edge per column (left half): last row of the collar trim (red or its ink)
    # in the window, gaps filled by interpolation, then a running max over 5 columns so
    # no column can poke up into the trim or the tan neck V
    redish = (c[..., 0] > 140) & (c[..., 1] < 95) & (c[..., 2] < 95) & (c[..., 0] - c[..., 1] > 80)
    xs_found, edge = [], []
    for x in range(645, 801):
        r = np.where(redish[440:566, x])[0]
        if len(r):
            runs = [q for q in np.split(r, np.where(np.diff(r) > 2)[0] + 1) if len(q) >= 4]
            if not runs:
                continue
            run = runs[0]
            bot = run[-1] + 440
            while bot + 1 < 566 and Lc[bot + 1, x] < 90:
                bot += 1
            xs_found.append(x)
            edge.append(bot)
    xx = np.arange(600, 801)
    e = np.interp(xx, xs_found, edge)
    e = ndi.maximum_filter1d(e, 5)
    top = {int(x): int(np.ceil(v)) + 1 + COLLAR_MARGIN for x, v in zip(xx, e)}
    # torso side contour (left): the dark run in x 612..652 per row; mask starts right of it
    left_edge = {}
    for y in range(Y_TOP_MIN, Y_BOT + 1):
        r = np.where(np.minimum(Lb[y, 612:652], Lc[y, 612:652]) < 95)[0]
        if len(r):
            runs = np.split(r, np.where(np.diff(r) > 1)[0] + 1)
            # torso contour = the run nearest x 636-642 (the arm's inner contour lies left of it)
            best = min(runs, key=lambda q: abs(612 + q.mean() - 638))
            left_edge[y] = 612 + best[-1] + 1 + CONTOUR_MARGIN
    for y in range(Y_TOP_MIN, Y_BOT + 1):
        xl = left_edge.get(y)
        if y < 552:
            # above the armpit junction there is no torso contour: shirt / chest from x 641
            xl = max(641, xl or 641)
        if xl is None:
            continue
        for x in range(xl, 801):
            t = top.get(x, Y_TOP_MIN)
            if y >= max(Y_TOP_MIN, t):
                m[y, x] = True
    # above the armpit junction (y < 548) the torso contour does not exist yet: keep the
    # shoulder / sleeve side out by requiring x >= 641 there
    m[:548, :641] = False
    # mirror to the right half
    m[:, 801:1600] = m[:, 799:0:-1]
    # sleeves: any sleeve-band pixel (red, left of x 660 / right of x 940, above the hem rows)
    # that is still inside is removed with a 2 px margin
    sleeve = red.copy()
    sleeve[:, 660:941] = False
    sleeve[625:] = False
    sleeve = ndi.binary_dilation(sleeve, iterations=2)
    print('sleeve px inside before cut:', int((sleeve & m).sum()))
    m &= ~sleeve
    # make the mask exactly mirror-symmetric about x = 800 (AND of both halves)
    left = m[:, :801] & m[:, 800:1601][:, ::-1]
    m = np.zeros_like(m)
    m[:, :801] = left
    m[:, 800:1601] = left[:, ::-1]
    Image.fromarray((m * 255).astype(np.uint8)).save(os.path.join(MEASURE, 'allowed_mask.png'))
    ys, xs = np.nonzero(m)
    info = dict(pixels=int(m.sum()), bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                rule='below collar lower edge + %d (min y %d), y <= %d, torso contour ink + %d px kept clear, '
                     'sleeve band (dilated 2) excluded, mirror-symmetric about x = 800' % (COLLAR_MARGIN, Y_TOP_MIN, Y_BOT, CONTOUR_MARGIN))
    json.dump(info, open(os.path.join(MEASURE, 'allowed_mask.json'), 'w'), indent=1)
    print(info)
    print('collar-based top at x 650..800 step 25:', [(x, top[x]) for x in range(650, 801, 25)])
    # overlays
    edge = m & ~ndi.binary_erosion(m)
    for kind, img in (('bare', b), ('clothed', c)):
        x0, y0, x1, y1 = 590, 470, 1010, 700
        o = img[y0:y1, x0:x1].astype(np.float64).copy()
        mm = m[y0:y1, x0:x1]
        o[~mm] = o[~mm] * 0.55 + np.array([40, 40, 60]) * 0.45
        e = edge[y0:y1, x0:x1]
        o[e] = [0, 230, 255]
        im = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).resize(((x1 - x0) * 2, (y1 - y0) * 2), Image.NEAREST)
        d = ImageDraw.Draw(im)
        d.text((6, 4), 'allowed mask (bright = may change), front %s v14' % kind, fill=(255, 255, 0))
        im.save(os.path.join(MEASURE, 'allowed_mask_overlay_%s.png' % kind))
    # whole-image check: no mask pixel above y 505 or in the head / neck / hair
    assert m[:Y_TOP_MIN].sum() == 0
    return m


if __name__ == '__main__':
    main()
