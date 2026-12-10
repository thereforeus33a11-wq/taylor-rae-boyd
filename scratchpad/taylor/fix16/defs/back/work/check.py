#!/usr/bin/env python3
"""Checks and look sheets for the back definition layer (fix round 1).
Writes work/r1/*.png and prints the numeric checks the reviewers asked for."""
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0, T + '/fix16/defs/tools')
import deflib as dl  # noqa: E402

B = T + '/fix16/defs/back'
R = B + '/work/r1'
UP = T + '/../drive_pkg/upload/02'


def L(a):
    return dl.luma(np.asarray(a, float))


def load(p):
    return np.array(Image.open(p).convert('RGB'))


b14 = load(f'{T}/fix14/back/bare_v14.png')
c14 = load(f'{T}/fix14/back/clothed_v14.png')
b16 = load(f'{B}/out/back_bare_defs_composite.png')
c16 = load(f'{B}/out/back_clothed_defs_composite.png')
v12b = load(f'{UP}/v12/bare_back_bare.png')
v07 = load(f'{UP}/v07/back_v7.png')


def crop(a, box, s, nearest=False):
    x0, y0, x1, y1 = box
    im = Image.fromarray(a[y0:y1, x0:x1])
    return im.resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST if nearest else Image.LANCZOS)


def iso(a, box, s, step=6):
    x0, y0, x1, y1 = box
    l = ndi.median_filter(L(a[y0:y1, x0:x1]), 3)
    q = np.floor(l / step) * step
    q = (q - q.min()) / max(q.max() - q.min(), 1) * 255
    return Image.fromarray(q.astype(np.uint8)).resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST).convert('RGB')


def sheet(tiles, labels, path, pad=6):
    w = sum(t.width for t in tiles) + pad * (len(tiles) - 1)
    h = max(t.height for t in tiles) + 16
    s = Image.new('RGB', (w, h), (30, 30, 30))
    d = ImageDraw.Draw(s)
    x = 0
    for t, lb in zip(tiles, labels):
        s.paste(t, (x, 16))
        d.text((x + 3, 2), lb, fill=(255, 230, 80))
        x += t.width + pad
    s.save(path)


def main():
    box = (690, 1000, 980, 1262)
    sheet([iso(b14, box, 2), iso(b16, box, 2), iso(v12b, box, 2)], ['v14b isophotes', 'v16b isophotes', 'v12b'],
          f'{R}/butt_iso_2x.png')
    sheet([crop(b14, box, 2), crop(b16, box, 2)], ['v14b', 'v16b'], f'{R}/butt_bare_2x.png')
    sheet([crop(c14, box, 2), crop(c16, box, 2)], ['v14c', 'v16c'], f'{R}/butt_clothed_2x.png')
    bx = (750, 1090, 850, 1240)
    sheet([crop(b14, bx, 4), crop(b16, bx, 4)], ['v14b', 'v16b'], f'{R}/innerL_4x.png')
    bx = (825, 1150, 925, 1250)
    sheet([crop(b14, bx, 4), crop(b16, bx, 4), crop(c16, bx, 4)], ['v14b', 'v16b', 'v16c'], f'{R}/innerR_4x.png')
    bx = (770, 1190, 880, 1245)
    sheet([crop(c14, bx, 6, True), crop(c16, bx, 6, True)], ['v14c', 'v16c'], f'{R}/clothed_crotch_6x.png')
    bx = (690, 840, 975, 1000)
    sheet([crop(b14, bx, 2), crop(b16, bx, 2), crop(c16, bx, 2), crop(v07, bx, 2)], ['v14b', 'v16b', 'v16c', 'v07'],
          f'{R}/lowback_2x.png')
    for nm, bx in (('VL', (742, 900, 800, 966)), ('VR', (862, 900, 920, 966))):
        sheet([crop(b14, bx, 6, True), crop(b16, bx, 6, True), crop(c16, bx, 6, True), crop(v07, bx, 6, True),
               crop(v12b, bx, 6, True)], ['v14b', 'v16b', 'v16c', 'v07', 'v12b'], f'{R}/sacral{nm}_6x.png')
    bx = (640, 1180, 1010, 1262)
    sheet([crop(b16, bx, 2)], ['v16b folds'], f'{R}/folds_bare_2x.png')
    sheet([crop(c16, bx, 2)], ['v16c folds'], f'{R}/folds_clothed_2x.png')

    # ---- numeric checks ----
    lb14, lb16, lc14, lc16 = L(b14), L(b16), L(c14), L(c16)
    db, dc = lb14 - lb16, lc14 - lc16
    fb = dl.figure_masks(b14)
    fc = dl.figure_masks(c14)
    shared = fb['skin'] & fc['skin'] & (np.abs(b14.astype(int) - c14.astype(int)).max(-1) == 0)
    diff = np.abs(db - dc)
    print('bare vs clothed |delta_b - delta_c| on identical shared skin: max %.2f, px>3: %d, px>2: %d'
          % (diff[shared].max(), int((diff[shared] > 3).sum()), int((diff[shared] > 2).sum())))
    yy, xx = np.nonzero(shared & (diff > 2))
    if len(yy):
        print('   where >2: bbox', xx.min(), yy.min(), xx.max(), yy.max())
    # seam test: adjacent-pixel jump of the drop (relative) where the base is smooth
    for nm, a14, d in (('bare', lb14, db), ('clothed', lc14, dc)):
        rel = d / np.maximum(a14, 1)
        smooth = (np.abs(ndi.sobel(ndi.gaussian_filter(a14, 0.7), 0)) + np.abs(ndi.sobel(ndi.gaussian_filter(a14, 0.7), 1))) < 12
        skin = (fb if nm == 'bare' else fc)['skin']
        ok = smooth & ndi.binary_erosion(skin, iterations=1) & (a14 > 90)
        jx = np.abs(np.diff(d, axis=1))
        jy = np.abs(np.diff(d, axis=0))
        mx = ok[:, 1:] & ok[:, :-1]
        my = ok[1:, :] & ok[:-1, :]
        bad = (jx >= 4) & mx
        bady = (jy >= 4) & my
        print(f'{nm} seam test (adjacent drop jump >= 4 luma on smooth skin): {int(bad.sum())} + {int(bady.sum())} px')
        for (yy, xx) in list(zip(*np.nonzero(bad)))[:8] + list(zip(*np.nonzero(bady)))[:8]:
            print('    at', xx, yy, 'drop', round(float(d[yy, xx]), 1))
    # clothed: darkening reaches the shorts ink on every row 1206-1234
    print('clothed rows: last skin px before shorts ink (left / right) and its drop')
    for y in range(1206, 1236, 4):
        row = lc14[y]
        # left: scan from x 760 rightwards to first ink (L<70)
        xl = next(x for x in range(760, 830) if row[x] < 70)
        xr = next(x for x in range(900, 830, -1) if row[x] < 70)
        print(f'  y {y}: L ink x {xl}: drop at x-1..x-4 {[round(float(dc[y, x]), 1) for x in range(xl - 1, xl - 5, -1)]}'
              f'   R ink x {xr}: drop at x+1..x+4 {[round(float(dc[y, x]), 1) for x in range(xr + 1, xr + 5)]}')
    # right factor along y 1220 and 1226
    for y in (1214, 1220, 1226):
        f = lb16[y, 838:900] / np.maximum(lb14[y, 838:900], 1)
        print(f'factor y{y} x838..899 step 4:', [round(float(v), 3) for v in f[::4]])
    # left outer edge of the band (drop >= 3 luma) per row
    print('left band outer edge (first x from the left with drop>=3) and drop profile:')
    for y in range(1060, 1225, 15):
        cx = 833 if y < 1190 else 828
        seg = db[y, 740:cx - 2]
        xs = np.nonzero(seg >= 3)[0]
        print(f'  y {y}: edge x {740 + xs[0] if len(xs) else None};  v16 luma x 760..826/6:',
              [int(v) for v in ndi.median_filter(lb16, 5)[y, 760:828:6]])
    print('right band outer edge (last x with drop>=3):')
    for y in range(1060, 1225, 15):
        seg = db[y, 836:1000]
        xs = np.nonzero(seg >= 3)[0]
        print(f'  y {y}: edge x {836 + xs[-1] if len(xs) else None}')
    # max relative drop of the lower butt
    for nm, box in (('L', (640, 1000, 830, 1250)), ('R', (834, 1000, 1010, 1250))):
        x0, y0, x1, y1 = box
        rel = (db / np.maximum(lb14, 1))[y0:y1, x0:x1]
        sk = fb['skin'][y0:y1, x0:x1]
        print(f'max relative drop side {nm}: {rel[sk].max():.3f}')


if __name__ == '__main__':
    main()
