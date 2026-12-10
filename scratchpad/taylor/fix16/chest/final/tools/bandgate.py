#!/usr/bin/env python3
"""bandgate.py [clothed.png] - hem band ink check against v14 (PICK step 9 gates).
Per column (x 690-910, centre V +-4 skipped): top ink weight, top ink core luma, bright line
above the top ink, top edge 10-90 % width, bottom ink weight. Weight = sum over the ink rows
of the coverage a = (L_side - L) / (L_side - 10), L_side = the shirt (above the darkest row)
or the red interior (below it) for the top ink; red / skin for the bottom ink."""
import os, sys, json
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.abspath(os.path.join(HERE, '..'))
R = os.path.abspath(os.path.join(FD, '..', '..', '..'))
L = lambda a: a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114


def col_stats(img, x):
    c = img[575:650, x]; Y = L(c)
    red = (c[:, 0] - c[:, 1] > 100) & (Y > 80)
    ri = np.nonzero(red)[0]
    if len(ri) < 4:
        return None
    runs = np.split(ri, np.where(np.diff(ri) > 1)[0] + 1)
    run = max(runs, key=len)
    r0, r1 = run[0], run[-1]
    Lred = np.median(Y[r0:r1 + 1])
    # top ink: rows above r0 down to the first row whose luma is under 200
    j = r0 - 1
    while j > 0 and Y[j] < 200:
        j -= 1
    top = np.arange(j + 1, r0)
    if len(top) == 0:
        return None
    Lsh = np.median(Y[max(j - 6, 0):max(j - 2, 1)])
    kmin = top[np.argmin(Y[top])]
    a = np.where(top <= kmin, (Lsh - Y[top]) / (Lsh - 10), (Lred - Y[top]) / (Lred - 10))
    wt = float(np.clip(a, 0, 1).sum())
    core = float(Y[top].min())
    bright = float(Y[max(j - 1, 0):j + 1].max())
    # 10-90 % width of the shirt -> ink edge along the column
    khi = j - 2 + int(np.argmax(Y[j - 2:j + 1]))          # bright line (or shirt) row
    prof = Y[khi:kmin + 1]
    Lhi = Y[khi]
    Cc = Lhi - core
    l90, l10 = Lhi - 0.1 * Cc, Lhi - 0.9 * Cc
    p = np.minimum.accumulate(prof)
    yy = np.arange(len(p), dtype=float)
    e = yy * 1e-9
    try:
        w = float(np.interp(-l10, -p + e, yy) - np.interp(-l90, -p + e, yy))
    except Exception:
        w = np.nan
    # bottom ink: rows after r1 until luma rises over 150
    k = r1 + 1
    bot = []
    while k < len(Y) and Y[k] < 150:
        bot.append(k); k += 1
    if not bot:
        return None
    bot = np.array(bot)
    Lsk = np.median(Y[k + 1:k + 4])
    kb = bot[np.argmin(Y[bot])]
    ab = np.where(bot <= kb, (Lred - Y[bot]) / (Lred - 10), (Lsk - Y[bot]) / (Lsk - 10))
    wb = float(np.clip(ab, 0, 1).sum())
    return dict(top_w=wt, core=core, bright=bright, edge=w, bot_w=wb)


def stats(img, xs):
    S = [col_stats(img, x) for x in xs]
    S = [s for s in S if s]
    g = lambda k: np.array([s[k] for s in S])
    return dict(n=len(S), top_w=float(np.median(g('top_w'))), bot_w=float(np.median(g('bot_w'))),
                core=float(np.median(g('core'))), bright_frac=float((g('bright') >= 244).mean()),
                edge=float(np.nanmedian(g('edge'))))


def main():
    cand = sys.argv[1] if len(sys.argv) > 1 else os.path.join(FD, 'clothed_v16chest.png')
    a = np.asarray(Image.open(os.path.join(R, 'fix14', 'front', 'clothed_v14.png')).convert('RGB')).astype(float)
    b = np.asarray(Image.open(cand).convert('RGB')).astype(float)
    xs = [x for x in range(690, 911) if abs(x - 800) > 4]
    v, n = stats(a, xs), stats(b, xs)
    res = dict(v14=v, new=n)
    res['gates'] = dict(
        core_le_v14=n['core'] <= v['core'],
        top_w_within_10pct=abs(n['top_w'] / v['top_w'] - 1) <= 0.10,
        bot_w_within_10pct=abs(n['bot_w'] / v['bot_w'] - 1) <= 0.10,
        bright_ge_75pct=n['bright_frac'] >= 0.75,
        edge_le_v14_plus_005=n['edge'] <= v['edge'] + 0.05)
    # join: weight on both sides of the crossfade (x 668-677 v14 kept vs 684-693 new) and mirror
    for nm, xa, xb in (('join_L', range(668, 678), range(684, 694)), ('join_R', range(923, 933), range(907, 917))):
        sa, sb = stats(b, list(xa)), stats(b, list(xb))
        va, vb = stats(a, list(xa)), stats(a, list(xb))
        res[nm] = dict(new_img=dict(kept_side_top_w=sa['top_w'], new_side_top_w=sb['top_w'], kept_side_bot_w=sa['bot_w'], new_side_bot_w=sb['bot_w']),
                       v14_img=dict(kept_side_top_w=va['top_w'], new_side_top_w=vb['top_w'], kept_side_bot_w=va['bot_w'], new_side_bot_w=vb['bot_w']))
    res['verdict'] = 'PASS' if all(res['gates'].values()) else 'FAIL'
    print(json.dumps(res, indent=1))
    if len(sys.argv) > 2:
        json.dump(res, open(sys.argv[2], 'w'), indent=1)


if __name__ == '__main__':
    main()
