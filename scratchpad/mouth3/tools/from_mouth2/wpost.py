"""Per-option repaint after the warp: his lip line (seam + two dark strokes), highlight, teeth, creases."""
import numpy as np
import mouthlib as M, wlib as W

CORE = M.hexc('#3A0303')
AA = M.hexc('#975455')
MID = M.hexc('#AF6262')
CREASE = M.hexc('#C98A86')
LOWER = M.hexc('#D88989')
TOOTH = M.hexc('#EEE3E6')
TOOTH_SH = M.hexc('#D9C6C9')
MOUTH_IN = M.hexc('#5E2226')
PRESS = M.hexc('#9A4E50')
USES = {'W3': {'crease_R': False}, 'W4': {'sneer_mark': False}}

# his line: [(t, width)], [(t, alpha)] for the his-right (image-left) and his-left strokes
R_W = [(0, 0.55), (0.12, 1.05), (0.35, 1.35), (0.75, 1.1), (1, 0.45)]
R_A = [(0, 0.7), (0.1, 1.0), (0.8, 1.0), (1, 0.25)]
L_W = [(0, 0.45), (0.2, 1.2), (0.5, 1.4), (0.85, 1.05), (1, 0.55)]
L_A = [(0, 0.25), (0.18, 1.0), (0.9, 1.0), (1, 0.8)]


def his_line(f, C, xr_end, xl_start, seam_a=0.8, dy_l=0.0, l_pts=None):
    xr, xl = C.CR[0], C.CL[0]
    W.stroke(f, W.line_pts(C, xr + 0.3, xl - 0.3), [(0, 0.5), (0.04, 1.0), (0.96, 1.0), (1, 0.5)], MID,
             [(0, 0.5), (0.05, seam_a), (0.95, seam_a), (1, 0.5)], mode='darken')
    pr = W.line_pts(C, xr + 0.2, xr_end)
    W.stroke(f, pr, [(t, w + 1.0) for t, w in R_W], AA, [(t, 0.55 * a) for t, a in R_A])
    W.stroke(f, pr, R_W, CORE, R_A)
    pl = l_pts or W.line_pts(C, xl_start, xl - 0.2, dy_l)
    W.stroke(f, pl, [(t, w + 1.0) for t, w in L_W], AA, [(t, 0.55 * a) for t, a in L_A])
    W.stroke(f, pl, L_W, CORE, L_A)


def highlight(f, info, k, rows=(0.4, 4.0), xr=None):
    M.dim_highlight(f, info, LOWER, k, rows=rows, xr=xr, roi=W.ROI)


def crease(f, pts, a):
    W.stroke(f, pts, [(0, 0.7), (0.5, 1.0), (1, 0.6)], CREASE, [(0, 0.3), (0.3, a), (1, 0.15)], mode='darken')


def post_W1(f, C, info, g):
    his_line(f, C, 833.0, 849.0)
    highlight(f, info, 0.7)
    crease(f, g['crease'], 0.55)


def opening(f, C, xa, xb, deep, deep_x, roi=W.ROI):
    """Fill the parted area between the line and the lower-lip top: soft dark-rose everywhere, deep interior only over deep_x."""
    top = lambda X: C.line(X)
    bot = lambda X: C.Lb(X)
    A = M.band_alpha(top, bot, xa, xb, roi, xfade=1.5)
    M.blend(f, roi, A * 0.7, AA, 'over')
    for dx in deep_x:
        wd = W.xramp(dx[0], dx[1], 2.0, 2.0, roi)
        M.blend(f, roi, A * wd * deep, MOUTH_IN, 'over')
    return A


def lower_top_edge(f, C, xa, xb, a=0.5):
    xs = np.linspace(xa, xb, 60)
    pts = list(zip(xs, C.Lb(xs) + 0.2))
    W.stroke(f, pts, [(0, 0.6), (0.2, 1.0), (0.8, 1.0), (1, 0.6)], AA, [(0, 0.0), (0.25, a), (0.75, a), (1, 0.0)], mode='darken')


def teeth_band(f, C, xa, xb, full, hmax, roi=W.ROI):
    def h(X):
        X = np.asarray(X, float)
        r = np.where(X < full[0], (X - xa) / (full[0] - xa), np.where(X > full[1], (xb - X) / (xb - full[1]), 1.0))
        r = np.clip(r, 0, 1)
        return hmax * (0.5 - 0.5 * np.cos(np.pi * r))
    gap = lambda X: np.maximum(C.Lb(X) - C.line(X) - 0.6, 0)
    top = lambda X: C.line(X) + 0.4
    bot = lambda X: C.line(X) + 0.4 + np.minimum(h(X), gap(X))
    A = M.band_alpha(top, bot, xa, xb, roi, xfade=1.5)
    M.blend(f, roi, A * 0.97, TOOTH, 'over')
    sh = M.band_alpha(top, lambda X: np.minimum(top(X) + 0.6, bot(X)), xa, xb, roi, xfade=1.5)
    M.blend(f, roi, sh * 0.6, TOOTH_SH, 'over')
    return A


def post_W2(f, C, info, g):
    xs0 = g['lower_top'][0][0]
    opening(f, C, xs0, C.CL[0] - 2.5, 0.55, [(851, 861)])
    # his line: right stroke as usual; over the teeth the core thins to ~0.6 px, then thickens into the curl
    xr, xl = C.CR[0], C.CL[0]
    W.stroke(f, W.line_pts(C, xr + 0.3, 846), [(0, 0.5), (0.04, 1.0), (1, 1.0)], MID, [(0, 0.5), (0.05, 0.8), (1, 0.8)])
    pr = W.line_pts(C, xr + 0.2, 834.0)
    W.stroke(f, pr, [(t, w + 1.0) for t, w in R_W], AA, [(t, 0.55 * a) for t, a in R_A])
    W.stroke(f, pr, R_W, CORE, R_A)
    pl = W.line_pts(C, 843.0, xl - 0.2)
    lw = [(0, 0.45), (0.12, 0.65), (0.7, 0.65), (0.82, 1.15), (0.93, 1.0), (1, 0.55)]
    la = [(0, 0.3), (0.12, 0.95), (1, 0.85)]
    W.stroke(f, pl, [(t, w + 0.8) for t, w in lw], AA, [(t, 0.45 * a) for t, a in la])
    W.stroke(f, pl, lw, CORE, la)
    teeth_band(f, C, 842, 868, (848, 860), 2.2)
    lower_top_edge(f, C, xs0 + 1, xl - 1.5, 0.3)
    highlight(f, info, 0.75, xr=(800, 850))
    highlight(f, info, 0.5, xr=(850, 880))
    crease(f, g['crease'], 0.5)


def post_W3(f, C, info, g):
    his_line(f, C, 829.0, 851.0)
    highlight(f, info, 0.9)
    crease(f, g['crease'], 0.55)


def post_W4(f, C, info, g, roi=W.ROI):
    xs0 = g['lower_top'][0][0]
    xr, xl = C.CR[0], C.CL[0]
    opening(f, C, xs0, xl - 2.0, 0.6, [(846, 850), (861, 868)])
    # line: pressed his-right half (one darker seam), right stroke; over the lifted part the core stays thin
    W.stroke(f, W.line_pts(C, xr + 0.3, 846), [(0, 0.5), (0.04, 1.1), (1, 1.0)], PRESS, [(0, 0.5), (0.05, 0.85), (0.9, 0.85), (1, 0.6)])
    pr = W.line_pts(C, xr + 0.2, 836.0)
    W.stroke(f, pr, [(t, w + 1.0) for t, w in R_W], AA, [(t, 0.55 * a) for t, a in R_A])
    W.stroke(f, pr, R_W, CORE, R_A)
    pl = W.line_pts(C, 844.0, xl - 0.2)
    lw = [(0, 0.45), (0.12, 0.8), (0.5, 0.7), (0.75, 1.05), (0.9, 1.1), (1, 0.55)]
    la = [(0, 0.3), (0.12, 0.95), (1, 0.85)]
    W.stroke(f, pl, [(t, w + 0.8) for t, w in lw], AA, [(t, 0.45 * a) for t, a in la])
    W.stroke(f, pl, lw, CORE, la)
    # incisor sliver (1 px) across x 849-856, right under the core
    top = lambda X: C.line(X) + 0.4
    A = M.band_alpha(top, lambda X: top(X) + 1.0, 849, 856.5, roi, xfade=1.0)
    M.blend(f, roi, A * 0.92, M.hexc('#E4D9DC'), 'over')
    # the canine: one pointed tooth hanging from the core; soft rose AA on its slanted sides only
    (ax, ay), (bx, by), (tx, ty) = g['canine']
    y_a = float(C.line(ax)) + 0.4; y_b = float(C.line(bx)) + 0.4
    M.blend(f, roi, W.poly_alpha([(ax - 0.5, y_a), (bx + 0.5, y_b), (tx, ty + 0.6)]) * 0.35, AA, 'over')
    T = np.minimum(W.poly_alpha([(ax, y_a), (bx, y_b), (tx, ty + 0.3)]) * 1.25, 1.0)
    M.blend(f, roi, T * 0.97, TOOTH, 'over')
    Ts = W.poly_alpha([(ax, y_a), (bx, y_b), (bx, y_b + 0.6), (ax, y_a + 0.6)]) * T
    M.blend(f, roi, Ts * 0.6, TOOTH_SH, 'over')
    lower_top_edge(f, C, xs0 + 1, xl - 1.5, 0.3)
    highlight(f, info, 0.55)
    highlight(f, info, 0.0, rows=(1.6, 6.0))
    crease(f, g['crease'], 0.5)


POST = {'W1': post_W1, 'W2': post_W2, 'W3': post_W3, 'W4': post_W4}
