"""His right: the his-left method mirrored. Start from the same s2 geometry interpolation
(w = 0.2330 of the way from the flat outline to the old outline, mirrored frame), then apply
the same tuck: the push is corrected row by row (smooth corrections, forward-only push) until the
profile matches the finished his-left profile at matching rows (same offset below the chord top:
his left 600 -> 835, his right 575 -> 812), within 1.5 px."""
import numpy as np, json, sys
from scipy.ndimage import gaussian_filter1d
from PIL import Image
sys.path.insert(0, __import__('os').path.dirname(__file__))
import side_build as SB
from solve_hisleft import W_S2, nan_smooth
OUT = SB.S + '/chest_swell/fix/'

def solve(left_png, iters=8, verbose=True):
    L = np.asarray(Image.open(left_png).convert('RGB')).astype(float)
    ysL, _, _, pL, _ = SB.profile(L, 'hisleft')
    TL = nan_smooth(pL, 1.5)
    view = 'hisright'; ys = SB.ys_of(view)
    D0 = SB.interp_D(view, W_S2)
    (xA, yA), (xB, yB) = SB.CHORD_ORIG[view]
    off = np.arange(0, yB - yA + 1)
    T = np.interp(off, ysL - ysL[0], TL)                     # his-left profile at matching offsets
    ys_p = yA + off
    cos = np.cos(np.arctan2(abs(xB - xA), yB - yA))
    tap = SB.taper(view)
    D = D0.copy()
    for it in range(iters):
        o8 = SB.build(view, D)
        _, cx, horiz, perp, _ = SB.profile(o8.astype(float), view)
        ps = nan_smooth(perp, 1.5)
        err = np.interp(ys, ys_p, T - ps, left=0, right=0)
        D = np.clip(D + gaussian_filter1d(err, 2.0) / cos * tap, 0, None)
        if verbose:
            raw = perp - T
            print(it, 'smoothed max|diff| %.2f' % np.abs(ps - T)[3:-3].max(), 'raw max|diff| %.2f' % np.nanmax(np.abs(raw)[3:-3]),
                  SB.stats(o8.astype(float), view)['max_d2_inner'])
    o8 = SB.build(view, D)
    return o8, D, D0, T, ys_p

if __name__ == '__main__':
    o8, D, D0, T, ys_p = solve(OUT + 'hisleft_tuck.png')
    Image.fromarray(o8).save(OUT + 'hisright_tuck.png')
    np.savez(OUT + 'hisright_tuck_info.npz', D=D, D0=D0, T=T, ys_p=ys_p, ys=SB.ys_of('hisright'))
    st = SB.stats(o8.astype(float), 'hisright'); print(json.dumps(st))
    _, _, _, perp, _ = SB.profile(o8.astype(float), 'hisright')
    print('max raw |R-L| at matching rows: %.2f' % np.nanmax(np.abs(perp - T)))
    print('max push %.1f px (w=0.233 alone: %.1f)' % (D.max(), D0.max()))
