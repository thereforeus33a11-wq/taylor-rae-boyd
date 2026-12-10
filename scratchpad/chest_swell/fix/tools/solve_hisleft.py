"""His left: s2 geometry (w = 0.2330, the exact weight the s2 level was built with), with the
reviewer's tuck below the fullest point. Rows y <= 705 keep the s2 push exactly. Below that the
push is reduced row by row until the measured profile follows the reviewer's target deviation
from the chord (768,600)-(662,835):
  y      720  735  750  765  780  795  810  825
  target 19.5 16.0 12.5  9.5  7.0  4.5  2.0  1.0
The push stays >= 0 everywhere (forward only), so the edge only ever covers canon background;
where it moves back relative to s2 the canon's own background is what shows."""
import numpy as np, json, sys
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from PIL import Image
sys.path.insert(0, __import__('os').path.dirname(__file__))
import side_build as SB

W_S2 = 0.2330360412597656
TAB_Y = [720, 735, 750, 765, 780, 795, 810, 825]
TAB_T = [19.5, 16.0, 12.5, 9.5, 7.0, 4.5, 2.0, 1.0]
OUT = SB.S + '/chest_swell/fix/'

def nan_smooth(v, sig):
    m = ~np.isnan(v); vv = np.where(m, v, 0.0)
    return gaussian_filter1d(vv, sig) / np.maximum(gaussian_filter1d(m.astype(float), sig), 1e-6)

def target_curve(ys_p, perp_s2_s):
    """T(y) on the chord rows: s2 (smoothed) up to 705, then PCHIP through the table, ending on s2's own value at 835."""
    y705 = float(perp_s2_s[ys_p == 705][0]); y835 = float(perp_s2_s[ys_p == 835][0])
    P = PchipInterpolator([705] + TAB_Y + [835], [y705] + TAB_T + [min(y835, 1.0)])
    T = perp_s2_s.copy(); sel = ys_p >= 705; T[sel] = P(ys_p[sel])
    return T

def solve(view='hisleft', iters=6, verbose=True):
    ys = SB.ys_of(view)
    D0 = SB.interp_D(view, W_S2)
    o8 = SB.build(view, D0)
    ys_p, cx, horiz, perp, ang = SB.profile(o8.astype(float), view)
    cos = np.cos(np.radians(ang))
    T = target_curve(ys_p, nan_smooth(perp, 1.5))
    D = D0.copy()
    blend = SB.ss((ys - 703) / 10.0)             # 0 at y <= 703: the s2 push is kept exactly above the fullest point
    for it in range(iters):
        o8 = SB.build(view, D)
        _, cx, horiz, perp, _ = SB.profile(o8.astype(float), view)
        ps = nan_smooth(perp, 1.5)
        err = np.interp(ys, ys_p, T - ps, left=0, right=0)
        D = D + blend * err / cos
        D = np.where(blend > 0, np.clip(gaussian_filter1d(D, 1.5), 0, None), D0)
        D = np.minimum(D, D0)                        # tuck only pulls back, never pushes further than s2
        if verbose:
            st = SB.stats(o8.astype(float), view)
            print(it, 'max|err| %.2f' % np.abs(err[(ys >= 705) & (ys <= 830)]).max(), st['every15'], st['max_d2_inner'], st['at_y'])
    o8 = SB.build(view, D)
    return o8, D, D0, T, ys_p

if __name__ == '__main__':
    o8, D, D0, T, ys_p = solve()
    Image.fromarray(o8).save(OUT + 'hisleft_tuck.png')
    np.savez(OUT + 'hisleft_tuck_info.npz', D=D, D0=D0, T=T, ys_p=ys_p, ys=SB.ys_of('hisleft'))
    st = SB.stats(o8.astype(float), 'hisleft')
    print(json.dumps(st))
    ys = SB.ys_of('hisleft')
    print('push reduction vs s2 (px) at table rows:', {y: round(float(D0[ys == y][0] - D[ys == y][0]), 2) for y in TAB_Y})
    print('target at table rows:', {y: round(float(T[ys_p == y][0]), 2) for y in TAB_Y})
