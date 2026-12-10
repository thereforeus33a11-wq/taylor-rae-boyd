"""bare hips = clothed hips with the shorts taken off (rows 977-1225).
Outside the shorts the clothed skin is used; under the shorts one clean pale layer; the hip outlines are the bare's,
with one clean rim band; one continuous fold per side; the crotch keeps the bare's anatomy."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import b2_chest as bc
F = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front'
Y0, Y1 = 977, 1226                      # bare-only rows
HX0, HY0, HX1, HY1 = 540, 960, 1080, 1245   # working crop


def row_edges(B, y, guess, side):
    """inner edge (continuous x) of the hip outline in row y; side=+1: left outline (inside to the right)."""
    g = L(B)[y]
    if side > 0:
        xa, xb = int(guess - 7), int(guess + 14)
        prof = g[xa:xb]; i = 0; seen = False
        while i < len(prof):
            if prof[i] < 60: seen = True
            elif seen and prof[i] >= 100: break
            i += 1
        a, b_ = prof[i - 1], prof[i]
        return xa + i - 1 + (100 - a) / max(b_ - a, 1e-3) + 0.5
    else:
        xa, xb = int(guess - 14), int(guess + 7)
        prof = g[xa:xb]; i = len(prof) - 1; seen = False
        while i >= 0:
            if prof[i] < 60: seen = True
            elif seen and prof[i] >= 100: break
            i -= 1
        a, b_ = prof[i + 1], prof[i]
        return xa + i + 1 - (100 - a) / max(b_ - a, 1e-3) + 0.5


GUIDE_L = [(940, 624.9), (972, 613.1), (1004, 601.7), (1036, 590.8), (1068, 580.5), (1100, 572.0), (1132, 565.5),
           (1164, 561.5), (1196, 560.3), (1240, 560.0)]
GUIDE_R = [(940, 982.0), (972, 994.4), (1004, 1004.6), (1036, 1016.1), (1068, 1026.2), (1100, 1035.5), (1132, 1042.7),
           (1164, 1048.1), (1196, 1051.5), (1240, 1053.0)]


def edges(B):
    ys = np.arange(HY0, HY1)
    gl = np.interp(ys, [p[0] for p in GUIDE_L], [p[1] for p in GUIDE_L])
    gr = np.interp(ys, [p[0] for p in GUIDE_R], [p[1] for p in GUIDE_R])
    eL = np.array([row_edges(B, y, gl[i], +1) for i, y in enumerate(ys)])
    eR = np.array([row_edges(B, y, gr[i], -1) for i, y in enumerate(ys)])
    return ys, eL, eR



LF_IDX = [(659.6, 972), (663.9, 980), (667.9, 988), (671.5, 996), (675.4, 1004), (679.4, 1012), (683.4, 1020), (687.4, 1028),
          (691.4, 1036), (695.5, 1044), (700.1, 1052), (704.5, 1060), (709.1, 1068), (714.0, 1076), (719.0, 1084), (724.0, 1092),
          (729.0, 1100), (734.0, 1108), (739.3, 1116), (745.0, 1124), (751.5, 1132), (758.0, 1140), (764.1, 1148), (770.9, 1156),
          (777.0, 1164), (781.0, 1172)]
FOLD_L = [(x + 0.5, y + 0.5) for x, y in LF_IDX]


def mirror_fold():
    P = np.array(FOLD_L[2:], float)            # from (668.4, 988.5) to the crotch
    A, Bp = P[0], P[-1]; d = Bp - A; Ln = np.hypot(*d); u = d / Ln; n = np.array([-u[1], u[0]])
    ts = (P - A) @ u / Ln; dev = (P - A) @ n
    A2 = np.array([879.0, 995.0]); B2 = np.array([809.6, 1172.5]); d2 = B2 - A2; L2 = np.hypot(*d2); u2 = d2 / L2
    n2 = np.array([u2[1], -u2[0]])
    if n2[0] < 0: n2 = -n2                    # outward = toward her left thigh (image-right)
    Q = A2[None, :] + ts[:, None] * L2 * u2[None, :] + (dev * L2 / Ln)[:, None] * n2[None, :]
    VL_top = [(898.5, 965.5), (894.5, 971.0), (890.5, 976.5), (887.0, 981.5), (883.8, 986.5), (881.0, 991.0)]
    return VL_top + [tuple(q) for q in Q]


FOLD_R = mirror_fold()
CLEFT = [(796.5, 1136.5), (796.4, 1146.5), (796.1, 1156.5), (795.8, 1165.5), (795.5, 1174.5)]


def rim_cols_row(y, side):
    t = np.clip((y - 976) / (1228 - 976), 0, 1)
    if side > 0:
        top = [(192, 216, 235), (190, 211, 231), (192, 208, 226)]; bot = [(180, 190, 203), (171, 173, 184), (186, 201, 208)]
        w = 7.6 + (9.5 - 7.6) * t
    else:
        top = [(216, 245, 254), (186, 204, 217), (211, 231, 239)]; bot = [(185, 202, 214), (176, 178, 189), (188, 207, 221)]
        w = 9.0 + (8.6 - 9.0) * t
    cols = [tuple(np.array(a, float) * (1 - t) + np.array(b, float) * t) for a, b in zip(top, bot)]
    return cols, w


def compose_h(B, C):
    from tuft import render, fringe_strands, patch_strands
    b = B[HY0:HY1, HX0:HX1].copy(); c = C[HY0:HY1, HX0:HX1].copy()
    H, W = b.shape[:2]
    ys, eL, eR = edges(B)
    eL = smooth1d(eL, 1.2); eR = smooth1d(eR, 1.2)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X = xx + HX0; Y = yy + HY0
    inter = (X + 0.5 > eL[:, None]) & (X + 0.5 < eR[:, None])
    rows = (Y >= Y0) & (Y < Y1)
    gb, gc = L(b), L(c)
    Rc, Gc, Bc_ = c[..., 0], c[..., 1], c[..., 2]
    skin_c = (Rc > Gc) & (Gc > Bc_) & (Rc - Bc_ > 35) & (gc > 90)
    mxb, mnb = b.max(-1), b.min(-1)
    bgB = (mxb - mnb < 12) & (gb > 180) & (gb < 228)
    SH = inter & ~skin_c & (Y >= 1000) & (Y < 1230)
    k5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    SH = cv2.morphologyEx(SH.astype(np.uint8), cv2.MORPH_CLOSE, k5).astype(bool) & inter
    grc = Gc / np.maximum(Rc, 1)
    cand = inter & ~SH & (grc > 0.765) & (gc > 164) & (Bc_ < Gc + 2) & dil(SH, 22)
    n, lab = cv2.connectedComponents(cand.astype(np.uint8), connectivity=4)
    tch = np.unique(lab[cand & dil(SH, 2)]); strip = np.isin(lab, tch[tch > 0]) & cand
    Rh = cv2.morphologyEx((SH | strip).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))).astype(bool) & inter
    strip = Rh & ~SH
    # the crotch keeps the bare's own anatomy (thigh gap, its outline and rims)
    K = (X >= 766) & (X < 828) & (Y >= 1166) & (Y < 1230)
    keepB = K & (bgB | dil(gb < 110, 3) | ((b[..., 2] > b[..., 0] - 5) & (gb > 150)))
    Rh &= ~keepB
    # ---- pale layer ----
    grb = b[..., 1] / np.maximum(b[..., 0], 1)
    yel_b = b[..., 1] - 0.8 * b[..., 0]; yel_c = Gc - 0.8 * Rc
    med = cv2.medianBlur(np.clip(gb, 0, 255).astype(np.uint8), 7).astype(np.float32)
    dep = np.minimum(X + 0.5 - eL[:, None], eR[:, None] - X - 0.5)
    validB = Rh & SH & (grb > 0.74) & (gb > 160) & ~dil(gb < 172, 3) & ~dil(gb < med - 4, 1) & ~dil(yel_b > 14, 2) & (dep > 12)
    validC = strip & ~dil(~Rh, 1) & ~dil(yel_c > 14, 2) & (dep > 12)
    M = validB | validC
    I = np.where(validB[..., None], b, c)
    F0 = nc_fill(I, ~M, valid=M)
    Wt = M.astype(np.float32) + 0.12
    P = cv2.GaussianBlur(F0 * Wt[..., None], (0, 0), 7.0) / cv2.GaussianBlur(Wt, (0, 0), 7.0)[..., None]
    # ---- assemble ----
    out = b.copy()
    zone = inter & rows & ~keepB
    out[zone] = np.where(Rh[zone][:, None], P[zone], c[zone])
    # strip/shorts -> tan step: the clothed tan line, pale side = layer
    skin = inter & ~Rh & ~dil(Rh, 2) & skin_c & (gc > 120)
    Tf = nc_fill(c, ~skin, valid=skin); Ls = L(Tf)
    e2 = rows & inter & ((dil(Rh, 2) & ~Rh & (gc > 110) & ~keepB) | (Rh & dil(inter & ~Rh & skin_c, 1)))
    f = np.clip((gc - Ls) / np.maximum(L(P) - Ls, 4), 0, 1)
    out[e2] = P[e2] * f[e2, None] + Tf[e2] * (1 - f[e2, None])
    D = dict(b=b, c=c, P=P, Rh=Rh, SH=SH, strip=strip, keepB=keepB, eL=eL, eR=eR, X=X, Y=Y, inter=inter, rows=rows)
    # ---- rims, row by row (ink AA at the inner edge, then the band, AA into the skin) ----
    ss = 8
    for i in range(H):
        y = HY0 + i
        if y < Y0 - 0 or y >= Y1: continue
        tr = 1.0                                           # profiles match the clothed rows at both ends
        for side, e in ((+1, eL[i]), (-1, eR[i])):
            cols, w = rim_cols_row(y, side)
            l0, m, l1 = [np.array(q, np.float32) for q in cols]
            lo = int(np.floor(e)) - 1 if side > 0 else int(np.floor(e - w)) - 2
            hi = int(np.ceil(e + w)) + 2 if side > 0 else int(np.ceil(e)) + 1
            for x in range(lo, hi):
                sub = x + (np.arange(ss) + 0.5) / ss
                dd = (sub - e) * side                     # depth inside the outline
                ink = dd < 0
                band = (dd >= 0) & (dd < w)
                cc = np.where((dd < 1.1)[:, None], l0, np.where((dd > w - 1.3)[:, None], l1, m))
                skin_px = out[i, x - HX0] if (dd >= w).all() else out[i, int(np.round(e + side * (w + 2.5))) - HX0]
                acc = np.where(ink[:, None], INK, np.where(band[:, None], cc, skin_px))
                newv = acc.mean(0)
                if (dd < -1.5).all(): continue                # pure ink: keep the bare's line
                out[i, x - HX0] = out[i, x - HX0] * (1 - tr) + newv * tr
    # ---- folds and cleft ----
    def scov(pts, wf):
        return stroke_cov((H, W), [(px - HX0, py - HY0) for px, py in pts], wf)
    fcol = np.array((44, 22, 18), np.float32)
    covL = scov(FOLD_L, taper(2.4, a=0.0, b=0.10, wmin=0.9, pw=0.9))
    covR = scov(FOLD_R, taper(2.3, a=0.0, b=0.10, wmin=0.9, pw=0.9))
    covC = scov(CLEFT, taper(1.7, a=0.55, b=0.0, wmin=0.3, pw=0.9))
    lim = (Y >= Y0 - 1).astype(np.float32)
    out = paint(out, np.maximum.reduce([covL, covR]) * lim, fcol)
    out = paint(out, covC, fcol)
    D['out_nohair'] = out.copy()
    # ---- pubic hair: the clothed fringe strands plus the patch below, one strand set ----
    Sf = fringe_strands()
    Sp = patch_strands()
    clip = inter.astype(np.float32) * (Y >= 975)
    Hh = (HX0, HY0)
    shift = lambda S: [(P_ - np.array(Hh, float)[None, :], w0) for P_, w0 in S]
    out, cov = render(out, shift(Sf) + shift(Sp), clip=clip)
    D['hair_cov'] = cov
    return out, D


if __name__ == '__main__':
    B = load(F + '/work/b_s2.png'); C = load(F + '/work/c_s10.png')
    out, D = compose_h(B, C)
    full = B.copy(); full[HY0:HY1, HX0:HX1] = out
    save(full, F + '/work/b_t3.png')
