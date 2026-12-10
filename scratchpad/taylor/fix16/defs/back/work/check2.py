#!/usr/bin/env python3
"""Look sheets and numeric checks for fix round 2 (writes work/r2/look/*.png, prints numbers)."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0, T + '/fix16/defs/tools')
sys.path.insert(0, T + '/fix16/defs/back/work')
import deflib as dl  # noqa: E402

B = T + '/fix16/defs/back'
O = B + '/work/r2/look'
os.makedirs(O, exist_ok=True)
U = T + '/../drive_pkg/upload/02'
P = {'b14': T + '/fix14/back/bare_v14.png', 'c14': T + '/fix14/back/clothed_v14.png',
     'b16': B + '/out/back_bare_defs_composite.png', 'c16': B + '/out/back_clothed_defs_composite.png',
     'v07': U + '/v07/back_v7.png', 'b12': U + '/v12/bare_back_bare.png', 'c12': U + '/v12/back_v12.png',
     'b14a': U + '/v14a/back_bare_v14a.png'}
_c = {}


def img(k):
    if k not in _c:
        p = P.get(k, k)
        _c[k] = np.array(Image.open(p).convert('RGB')) if os.path.exists(p) else None
    return _c[k]


def L(a):
    return dl.luma(np.asarray(a, float))


def crop(k, box, s, enh=None, nearest=True):
    a = img(k)
    x0, y0, x1, y1 = box
    c = a[y0:y1, x0:x1].astype(float)
    if enh:
        lo, hi = enh
        c = np.clip((c - lo) / (hi - lo) * 255, 0, 255)
    im = Image.fromarray(c.astype(np.uint8))
    return im.resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST if nearest else Image.LANCZOS)


def iso(k, box, s, step=4, mirror=False):
    x0, y0, x1, y1 = box
    l = ndi.median_filter(L(img(k)[y0:y1, x0:x1]), 3)
    if mirror:
        l = l[:, ::-1]
    q = (np.floor(l / step) % 2) * 50 + np.clip((l - 140) * 1.6, 0, 205)
    return Image.fromarray(q.astype(np.uint8)).resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST).convert('RGB')


def sheet(tiles, labels, path, cols=None, pad=6):
    cols = cols or len(tiles)
    w = max(t.width for t in tiles)
    h = max(t.height for t in tiles)
    rows = (len(tiles) + cols - 1) // cols
    s = Image.new('RGB', (cols * (w + pad), rows * (h + 18)), (30, 30, 30))
    d = ImageDraw.Draw(s)
    for i, (t, lb) in enumerate(zip(tiles, labels)):
        x, y = (i % cols) * (w + pad), (i // cols) * (h + 18)
        s.paste(t, (x, y + 16))
        d.text((x + 3, y + 2), lb, fill=(255, 230, 80))
    s.save(path)
    print('sheet', path)


def main():
    # butt overview + isophotes
    box = (690, 1000, 975, 1262)
    sheet([crop('b14', box, 2, nearest=False), crop('b16', box, 2, nearest=False), crop('b12', box, 2, nearest=False)],
          ['v14b', 'v16b r2', 'v12b'], f'{O}/butt_2x.png')
    sheet([iso('b14', box, 2), iso('b16', box, 2), iso('b12', box, 2)], ['v14b iso', 'v16b r2 iso', 'v12b iso'],
          f'{O}/butt_iso_2x.png')
    # L vs mirrored R (mirror axis = cleft ~ x 830.5)
    bl = (700, 1020, 831, 1250)
    br = (830, 1020, 961, 1250)
    tl = [iso('b16', bl, 3), iso('b16', br, 3, mirror=True), iso('b12', bl, 3), iso('b12', br, 3, mirror=True)]
    sheet(tl, ['v16b left', 'v16b right mirrored', 'v12b left', 'v12b right mirrored'], f'{O}/LR_mirror_iso_3x.png')
    en = (150, 225)
    tl = [crop('b16', bl, 3, en), Image.fromarray(np.array(crop('b16', br, 3, en))[:, ::-1])]
    sheet(tl, ['v16b left enh', 'v16b right mirrored enh'], f'{O}/LR_mirror_enh_3x.png')
    # lower back
    bx = (735, 880, 925, 990)
    sheet([crop('v07', bx, 4), crop('b16', bx, 4), crop('b12', bx, 4), crop('c16', bx, 4)],
          ['v07', 'v16b r2', 'v12b', 'v16c r2'], f'{O}/lowback_4x.png', cols=2)
    sheet([crop('b14', (690, 840, 975, 1000), 2, nearest=False), crop('b16', (690, 840, 975, 1000), 2, nearest=False),
           crop('v07', (690, 840, 975, 1000), 2, nearest=False)], ['v14b', 'v16b r2', 'v07'], f'{O}/lowback_2x.png')
    for nm, bx in (('VL', (742, 900, 800, 966)), ('VR', (862, 900, 920, 966))):
        sheet([crop('b14', bx, 6), crop('b16', bx, 6), crop('c16', bx, 6), crop('v07', bx, 6), crop('b12', bx, 6)],
              ['v14b', 'v16b', 'v16c', 'v07', 'v12b'], f'{O}/sacral{nm}_6x.png')
    # spine
    bx = (818, 885, 846, 948)
    sheet([crop('b14', bx, 8), crop('b16', bx, 8), crop('c16', bx, 8)], ['v14b', 'v16b', 'v16c'], f'{O}/spine_8x.png')
    # hair tips (reviewer spots)
    for nm, bx in (('centre', (805, 860, 845, 900)), ('R', (915, 828, 945, 862)), ('mid', (860, 845, 880, 875))):
        sheet([crop('b14', bx, 10), crop('b16', bx, 10)], ['v14b', 'v16b'], f'{O}/hairtip_{nm}_10x.png')
    # flanks enhanced
    for nm, bx in (('L', (645, 820, 735, 960)), ('R', (925, 830, 1015, 965))):
        sheet([crop('b14', bx, 3, (120, 200)), crop('b16', bx, 3, (120, 200)), crop('c16', bx, 3, (120, 200))],
              ['v14b enh', 'v16b enh', 'v16c enh'], f'{O}/flank{nm}_3x.png')
    # folds
    for nm, bx in (('L', (650, 1180, 830, 1260)), ('R', (830, 1180, 1012, 1260))):
        sheet([crop('v07', bx, 3, nearest=False), crop('b14', bx, 3, nearest=False), crop('b16', bx, 3, nearest=False),
               crop('c16', bx, 3, nearest=False)], ['v07', 'v14b', 'v16b r2', 'v16c r2'], f'{O}/fold{nm}_3x.png', cols=2)
    bx = (640, 1100, 1015, 1262)
    sheet([crop('v07', bx, 2, nearest=False), crop('c16', bx, 2, nearest=False), crop('b16', bx, 2, nearest=False)],
          ['v07', 'v16c r2', 'v16b r2'], f'{O}/folds_2x.png', cols=1)
    # ankles
    for nm, bx in (('R', (975, 2285, 1015, 2335)), ('L', (640, 2285, 680, 2335))):
        sheet([crop('b14', bx, 8), crop('b16', bx, 8), crop('c16', bx, 8)], ['v14b', 'v16b', 'v16c'], f'{O}/ank{nm}_8x.png')
    # full torso 1x
    bx = (560, 780, 1110, 1300)
    sheet([crop('b14', bx, 1), crop('b16', bx, 1), crop('c16', bx, 1), crop('v07', bx, 1)],
          ['v14b', 'v16b r2', 'v16c r2', 'v07'], f'{O}/torso_1x.png')

    # ---------------- numbers ----------------
    for kind in ('bare', 'clothed'):
        b14 = img('b14' if kind == 'bare' else 'c14')
        b16 = img('b16' if kind == 'bare' else 'c16')
        fm = dl.figure_masks(b14)
        a = b14.astype(float)
        R_, G_, B_ = a[..., 0], a[..., 1], a[..., 2]
        ht = (G_ / np.maximum(R_, 1) > 0.78) & (B_ / np.maximum(G_, 1) < 0.9) & ~fm['rim']
        ch = np.any(b16 != b14, axis=-1)
        win = np.zeros_like(ch)
        win[:925, 650:1010] = True
        print(f'{kind}: changed px passing the hair test (y<925, x 650-1010): {int((ch & ht & win).sum())}')
        for (x, y) in ((831, 886), (819, 895), (931, 840), (871, 855), (809, 867), (812, 870)):
            sub = (slice(y - 3, y + 4), slice(x - 3, x + 4))
            hp = ht[sub]
            print(f'   spot ({x},{y}): {int(hp.sum())} hair px in 7x7, identical: {bool((b16[sub][hp] == b14[sub][hp]).all())}')
        # flank: any change below y 865 left (x<705) / below 870 right (x>950) above y 950
        fl = ch.copy()
        fl[:, 705:950] = False
        fl[:865, :705] = False
        fl[:870, 950:] = False
        fl[950:] = False
        print(f'   flank changes (x<705 & y>=865, x>950 & y>=870, y<950): {int(fl.sum())}')
    lb14, lb16, lc14, lc16 = L(img('b14')), L(img('b16')), L(img('c14')), L(img('c16'))
    db = lb14 - lb16
    l7 = L(img('v07'))
    print('sacral V row minima of the bare darkening (luma) and v07 darkening rel. to its own row median:')
    for y in range(912, 960, 3):
        rl = db[y, 745:800]
        rr = db[y, 860:915]
        print(f'  y {y}: L max drop {rl.max():5.1f} at x {745 + int(np.argmax(rl))}   R max drop {rr.max():5.1f} at x '
              f'{860 + int(np.argmax(rr))}   rel L {rl.max() / lb14[y, 745 + int(np.argmax(rl))] * 100:4.1f}%')
    print('spine column (bare composite luma at x 831/832/833, rows 925-944):')
    lb = lb16
    for y in range(925, 945, 2):
        print(f'  y {y}: {int(lb[y, 830])} {int(lb[y, 831])} {int(lb[y, 832])} {int(lb[y, 833])}  base {int(lb14[y, 831])} '
              f'{int(lb14[y, 832])}   RGB832 {img("b16")[y, 832].tolist()}')
    print('clothed spine column x 831-832, rows 932-946:', [(y, int(lc16[y, 831]), int(lc16[y, 832]), int(lc14[y, 832]))
                                                            for y in range(932, 947, 2)])
    print('fold band per column (bare): rows with drop >= 8 luma above the fold, composite min / median in band, v07 rows < 140')
    for x in (672, 685, 700, 715, 730, 745, 760, 775, 790, 865, 880, 895, 910, 925, 940, 955, 970, 985, 995):
        col = db[1180:1250, x]
        fy = 1180 + int(np.argmin(lb14[1215:1262, x])) + 35
        rows = np.nonzero(col >= 8)[0]
        n = len(rows)
        cmin = lb16[fy - 30:fy - 2, x].min()
        cmed = np.median(lb16[fy - 12:fy - 2, x])
        v7 = int((l7[1190:fy, x] < 140).sum())
        print(f'  x {x}: fold y {fy}, rows>=8: {n:2d} (from {1180 + rows[0] if n else None}), core min {cmin:5.1f} '
              f'med(last 10) {cmed:5.1f}, base med {np.median(lb14[fy - 12:fy - 2, x]):5.1f}, v07 rows<140: {v7}')
    print('monotone check (composite should not get lighter toward the fold), bare, x 790-875:')
    for x in (790, 796, 800, 856, 862, 866, 872):
        fy = 1215 + int(np.argmin(lb14[1215:1262, x]))
        c = ndi.median_filter(lb16, 3)[fy - 26:fy - 1, x]
        k = int(np.argmin(c))
        rise = c[k:].max() - c[k]
        print(f'  x {x}: fold {fy}, darkest {c[k]:.0f} at y {fy - 26 + k}, max rise below it {rise:.1f}  col {c.astype(int).tolist()}')
    print('ankle R stroke drop at the rim edge (bare), rows 2296-2308:')
    rim = dl.figure_masks(img('b14'))['rim']
    for y in range(2294, 2310, 2):
        xs = [x for x in range(990, 1012) if rim[y, x]]
        if xs:
            xe = xs[0] - 1
            print(f'  y {y}: rim starts x {xs[0]}, drop at x {xe}: {db[y, xe]:.1f}, x {xe - 1}: {db[y, xe - 1]:.1f}')
    print('left ankle:')
    for y in range(2294, 2310, 2):
        xs = [x for x in range(645, 668) if rim[y, x]]
        if xs:
            xe = xs[-1] + 1
            print(f'  y {y}: rim ends x {xs[-1]}, drop at x {xe}: {db[y, xe]:.1f}')


if __name__ == '__main__':
    main()
