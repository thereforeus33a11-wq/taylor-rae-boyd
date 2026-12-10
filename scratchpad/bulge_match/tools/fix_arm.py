"""Fix B: his-right's right arm and hand := his-left's left arm and hand, mirrored (dx +2, dy 0).

usage: python3 fix_arm.py HISLEFT HISRIGHT ARM_MASKS_PKL OUT_PNG WORKDIR

- HISLEFT / HISRIGHT: the display-set side views (read only).
- ARM_MASKS_PKL: measure/tools/_arm_masks.pkl (arm skin runs + hand masks from the ARM tools, read only).
- OUT_PNG: new his-right (original orientation).
- WORKDIR: writes fixarm_state.npz (masks, seam, maps) and fixarm_log.json for the proof.

Method (SPEC.md section 3): his-left's arm below a minimum-difference seam on rows 825-835 (inside B4's 825-865) is moved 2 px back
(mirrored frame), with a per-row edge warp on rows 820-900 so the arm edges equal his-right's at the seam and
ease to the source's own by row 900; rigid whole-pixel copy below 900. The cel outline's outer anti-alias is
re-matted on the destination. What the old forearm/hand covered is rebuilt from his-right's own surroundings.
"""
import json
import os
import pickle
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy import sparse
from scipy.sparse.linalg import spsolve

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from armfix_core import (W, H, DX, SEAM_Y0, SEAM_Y1, EASE_END, luma, smoothstep, edges_rows, core_mask,
                         front_skin_edge,
                         source_matte, build_maps, to_target, find_seam, outline_centre)

RNG = np.random.default_rng(20261209)
TAB = (821, 1080, 835, 1101)          # mirrored box of the back tab (kept byte-identical)


def grain(shape, sigma, blur=0.6):
    n = RNG.normal(0, 1, shape[:2])
    n = ndi.gaussian_filter(n, blur)
    n *= sigma / max(n.std(), 1e-6)
    return np.repeat(n[..., None], 3, -1)


def runs(b):
    d = np.diff(np.concatenate([[0], b.astype(np.int8), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


# ------------------------------------------------------------------ screened membrane (residual fill)
def membrane(res_known, known, dom, screen=0.0):
    """Solve (4 + screen) r_p - sum_{q in N(p), q in dom|known} r_q = sum of known neighbours' values, for p in dom.
    Neighbours that are neither in dom nor known are left out (free boundary)."""
    idx = -np.ones(dom.shape, int)
    ys, xs = np.where(dom)
    idx[ys, xs] = np.arange(len(ys))
    rows, cols, vals = [], [], []
    rhs = np.zeros((len(ys), res_known.shape[-1]))
    for k, (y, x) in enumerate(zip(ys, xs)):
        deg = 0
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            yy, xx = y + dy, x + dx
            if dom[yy, xx]:
                rows.append(k); cols.append(idx[yy, xx]); vals.append(-1.0); deg += 1
            elif known[yy, xx]:
                rhs[k] += res_known[yy, xx]; deg += 1
        rows.append(k); cols.append(k); vals.append(deg + screen + 1e-9)
    Am = sparse.csr_matrix((vals, (rows, cols)), shape=(len(ys), len(ys)))
    sol = np.stack([spsolve(Am, rhs[:, c]) for c in range(rhs.shape[1])], -1)
    out = np.zeros(res_known.shape)
    out[ys, xs] = sol
    return out


def main(p_left, p_right, p_pkl, p_out, work):
    log = {}
    A = np.asarray(Image.open(p_left).convert('RGB')).astype(float)
    B0 = np.asarray(Image.open(p_right).convert('RGB'))
    B = B0[:, ::-1].astype(float).copy()
    MK = pickle.load(open(p_pkl, 'rb'))['MK']
    aL, aR = MK['hisleft']['arm'], MK['hisright']['arm']
    LA, LB = luma(A), luma(B)

    # ---------------------------------------------------------- source matte, warp, seam
    KL = core_mask(aL, MK['hisleft']['hand'], 790, L=luma(A))
    log['core_glove_notch_px_added'] = core_mask.added
    LA0 = luma(A)
    fel = {y: front_skin_edge(LA0, y, aL[y][0]) for y in aL if 911 <= y <= 1215}
    alpha, S, D, rD, n_peel = source_matte(A, KL, neutral_rows=(790, 910), front_edge_limit=fel)
    log["core_peeled_px"] = n_peel
    # rows 978-992: his-left's waist contour merges into the front arm line and widens it by ~1 px; rows 1036-1079:
    # his-left's own band touches the line (dark on dark, no usable surround). There the line's outer edge is
    # rebuilt at the line's own width from its inner edge, so the outer side shows his-right's own pixels
    A = A.copy()
    for y in list(range(978, 993)) + list(range(1036, 1080)):
        r = LA0[y]
        x0 = int(aL[y][0])
        xi = None
        for x in range(x0 + 6, x0 - 8, -1):           # inner edge: skin -> line crossing of luma 110
            if r[x] >= 110 > r[x - 1]:
                xi = x - 1 + (110 - r[x - 1]) / (r[x] - r[x - 1])
                break
        if xi is None:
            continue
        xo = xi - (4.05 if y < 1000 else 4.15)           # 4.15 = line width on rows 1026-1038
        xa = int(np.ceil(xo + 0.5))                      # first fully covered px
        xd = xa + int(np.argmin(r[xa:int(xi) + 1]))      # line core (darkest px inside the line)
        F = A[y, xd].copy()
        for x in range(int(np.floor(xo)) - 3, xd):   # outer edge .. core: solid line colour, AA by coverage
            c = float(np.clip(x + 0.5 - xo, 0, 1))
            alpha[y, x] = c
            A[y, x] = c * F + (1 - c) * S[y, x]
        for x in range(xd, int(xi) + 3):             # core .. skin: his-left's own px, all arm
            alpha[y, x] = 1.0
    # rows 858-912: his-left's front line runs into the black tee here, so its redness matte leaves only a soft
    # partial line. Rebuild it as a solid cel line from its inner (skin) edge: width and core colour ease from
    # his-right's own line at the seam (rows 851-866) to his-left's clean line below the tee (rows 905-911)
    LBm = luma(B)

    def line_meas(img, Limg, rows, x0f):
        ws, cs = [], []
        for y in rows:
            r = Limg[y]
            x0 = int(x0f(y))
            xi_ = xo_ = None
            for x in range(x0 + 8, x0 - 8, -1):
                if r[x] >= 110 > r[x - 1]:
                    xi_ = x - 1 + (110 - r[x - 1]) / (r[x] - r[x - 1])
                    break
            if xi_ is None:
                continue
            for x in range(int(xi_) - 1, int(xi_) - 9, -1):
                if r[x - 1] >= 110 > r[x]:
                    xo_ = x - 1 + (r[x - 1] - 110) / (r[x - 1] - r[x])
                    break
            k = int(xi_) - 3 + int(np.argmin(r[int(xi_) - 3:int(xi_)]))
            cs.append(img[y, k])
            if xo_ is not None:
                ws.append(xi_ - xo_)
        return float(np.median(ws)), np.median(np.array(cs), 0)

    wB, FB = line_meas(B, LBm, range(851, 867), lambda y: aR[y][0])
    wS, FS = line_meas(A, LA0, range(905, 912), lambda y: aL[y][0])
    log['junction_line'] = {'his_right_width': round(wB, 2), 'his_right_core_rgb': FB.round(1).tolist(),
                            'his_left_width': round(wS, 2), 'his_left_core_rgb': FS.round(1).tolist(),
                            'rows': [858, 912]}
    for y in range(858, 913):
        r = LA0[y]
        x0 = int(aL[y][0])
        xi = None
        for x in range(x0 + 8, x0 - 8, -1):
            if r[x] >= 110 > r[x - 1]:
                xi = x - 1 + (110 - r[x - 1]) / (r[x] - r[x - 1])
                break
        if xi is None:
            continue
        t = smoothstep((y - 865) / 40.0)
        w = wB + t * (wS - wB)
        F = FB + t * (FS - FB)
        xo = xi - w
        xc = int(np.floor(xi - 1.0))
        for x in range(int(np.floor(xo)) - 10, int(np.floor(xo)) - 3):
            alpha[y, x] = 0.0
        for x in range(int(np.floor(xo)) - 3, xc + 1):
            c = float(np.clip(x + 0.5 - xo, 0, 1))
            alpha[y, x] = c
            A[y, x] = c * F + (1 - c) * S[y, x]
        for x in range(xc + 1, int(xi) + 3):
            alpha[y, x] = 1.0

    ys = np.arange(800, 1000)
    fS, bS = edges_rows(LA, aL, ys, dx=DX)
    fR, bR = edges_rows(LB, aR, ys)
    maps = build_maps(fR, bR, fS, bS, ys)
    Aw, aw, Sw = to_target(A, maps), to_target(alpha, maps), to_target(S, maps)
    Kw = to_target(KL.astype(float), maps) > 0.5
    SEAM_ROWS = (825, 835)    # inside B4 825-865: the top rows, where his-right has least blush (G -10 vs -16..-25 lower)
    seam, (sxa, sxb) = find_seam(B, Aw, fR, bR, ys, y0=SEAM_ROWS[0], y1=SEAM_ROWS[1])
    seam_y = np.full(W, SEAM_Y1, float)
    for x in range(W):
        if x < sxa:
            seam_y[x] = seam[sxa]
        elif x > sxb:
            seam_y[x] = seam[sxb]
        else:
            seam_y[x] = seam[x]
    yy = np.arange(H)[:, None]
    w_seam = np.clip((yy - seam_y[None, :] + 1.5) / 3.0, 0, 1)      # 3 px feather around the seam
    below = yy >= seam_y[None, :] - 1.5
    log['seam'] = {'x_range': [int(sxa), int(sxb)], 'rows': [int(min(seam.values())), int(max(seam.values()))]}
    log['warp_edges'] = {str(y): [round(v, 1) for v in maps[y]] for y in range(820, 905, 5)}

    # new arm (target frame)
    a_new = np.where(below, aw, 0.0)
    Knew = (a_new >= 0.999)

    # ---------------------------------------------------------- old arm and the rebuild set
    KR = core_mask(aR, MK['hisright']['hand'], 790)
    tab = np.zeros((H, W), bool)
    tab[TAB[1] - 1:TAB[3] + 2, TAB[0] - 1:TAB[2] + 2] = True
    tab4 = ndi.binary_dilation(tab, iterations=4)
    O = ndi.binary_dilation(KR, iterations=5) & (yy >= seam_y[None, :] + 2) & ~tab
    need = O & ~Knew
    Dest = B.copy()

    # outline centres (smoothed): old front line xo(y), new front line xn(y), old back line xb(y)
    def smooth_dict(d, s=1.5):
        k = sorted(d)
        v = ndi.gaussian_filter1d(np.array([d[i] for i in k], float), s, mode='nearest')
        return dict(zip(k, v))
    xo = smooth_dict({y: outline_centre(LB, y, aR[y][0], 'f') for y in aR if y >= 800})
    xb = smooth_dict({y: outline_centre(LB, y, aR[y][1], 'b') for y in aR if y >= 800})
    xn_d = {}
    for y in range(800, 1220):
        if y <= EASE_END and y in maps:
            xn_d[y] = maps[y][0] - (front_skin_edge(LA, y, aL[y][0]) - outline_centre(LA, y, aL[y][0], 'f')
                                    if y > 905 else float(np.interp(y, [865, 905], [2.3, 3.5])))
        elif y in aL:
            xn_d[y] = outline_centre(LA, y, aL[y][0], 'f') + DX
    xn = smooth_dict(xn_d)

    centre_new = {}
    for y in range(800, 1480):
        xs = np.where(Knew[y])[0]
        if len(xs):
            centre_new[y] = 0.5 * (xs.min() + xs.max())
    front = np.zeros((H, W), bool)
    back = np.zeros((H, W), bool)
    for y in range(800, 1480):
        c = centre_new.get(y)
        if c is None:
            front[y] = need[y]
            continue
        front[y, :int(c)] = need[y, :int(c)]
        back[y, int(c):] = need[y, int(c):]

    # ---------------------------------------------------------- (1) back side: background behind the arm
    zb = back & (yy < 990)
    for y in np.where(zb.any(1))[0]:
        ref = xb.get(y, np.where(zb[y])[0].max())
        bgc = np.median(B[y, int(ref) + 8:int(ref) + 20], 0)
        Dest[y, zb[y]] = bgc
    Dest[zb] += grain((H, W), 0.4)[zb]
    log['zone_back_bg_px'] = int(zb.sum())

    # ---------------------------------------------------------- (2) waist gap (lens): rows up to 884 = background
    lens_bg = np.median(B[862:884, 857:862].reshape(-1, 3), 0)
    z_top = front & (yy < 884)
    for y in np.where(z_top.any(1))[0]:
        x_o = xo.get(y)
        seg = B[y, int(x_o) - 14:int(x_o) - 2]
        Ls_ = luma(seg)
        okb = (Ls_ > 150) & ((seg.max(1) - seg.min(1)) < 25)
        xs = np.where(z_top[y])[0]
        if okb.sum() >= 2:
            Dest[y, xs] = np.median(seg[okb], 0)
        else:
            for x in xs:
                Dest[y, x] = B[y, int(round(2 * (x_o - 4) - x))]
    Dest[z_top] += grain((H, W), 0.4)[z_top]

    # lens bottom: its lower contour, continued on its own line until it meets the new arm line
    cpts = []
    for y in range(884, 893):
        seg = LB[y, 852:int(xo[y]) - 3]
        cpts.append((y, 852 + int(np.argmin(seg))))
    cy = np.array([p[0] for p in cpts]); cx = np.array([p[1] for p in cpts], float)
    pc = np.polyfit(cy, cx, 1)
    line_rgb = np.median(np.array([B[y, int(round(np.polyval(pc, y)))] for y in range(885, 893)]), 0)
    meet = None
    for y in range(884, 930):
        if np.polyval(pc, y) >= xn[y] - 2.5:
            meet = y
            break
    cosv = np.cos(np.arctan(pc[0]))
    z_lens = front & (yy >= 884) & (yy < meet)
    for y in range(884, meet):
        xs = np.where(z_lens[y])[0]
        if len(xs) == 0:
            continue
        xc = np.polyval(pc, y)
        skin = np.median(B[y, 849:int(min(856, xc - 2))], 0) if y < 894 else np.median(B[y, 849:856], 0)
        for x in xs:
            sd = (x - xc) * cosv
            side = lens_bg if sd > 0 else skin
            al = float(np.clip(1.0 - (abs(sd) - 1.0) / 1.2, 0, 1))
            Dest[y, x] = (1 - al) * side + al * line_rgb
    Dest[z_lens] += grain((H, W), 0.5)[z_lens]
    log['lens'] = {'contour_x_eq_a*y+b': [round(float(pc[0]), 3), round(float(pc[1]), 1)],
                   'contour_rows_measured': [884, 892], 'meets_new_arm_line_row': int(meet),
                   'lens_bg_rgb': [round(float(v), 1) for v in lens_bg]}

    # ---------------------------------------------------------- band top line (fit on clear columns)
    btop = []
    for x in range(800, 853):
        col = LB[990:1080, x]
        for i in range(3, len(col)):
            if col[i] < 70 and col[i - 3] > 110:
                btop.append((x, 990 + i)); break
    bx = np.array([p[0] for p in btop], float); by = np.array([p[1] for p in btop], float)
    sel = bx >= 825
    pb = np.polyfit(bx[sel], by[sel], 1)
    slope_b = float(pb[0])
    y_top = lambda x: np.polyval(pb, x)
    y_low = lambda x: 1101.0 + slope_b * (x - 835.0)          # band lower edge, parallel to the top, from the tab foot
    log['band'] = {'top_fit_y_eq_a*x+b': [round(slope_b, 3), round(float(pb[1]), 1)],
                   'top_y_at': {str(x): round(float(y_top(x)), 1) for x in (840, 855, 870)},
                   'lower_edge_y_at': {str(x): round(float(y_low(x)), 1) for x in (840, 855, 870)}}

    # ---------------------------------------------------------- (3) waist skin from the lens meeting row to the band
    # (3a) rows meet..924: mauve shadow band, per-row extension of the window xo-12..xo-4 (no line, no rim)
    # (3b) rows 925..975: copy along the shadow terminator (it runs down and back), from skin clear of the old line
    # (3c) rows 976..band top: the skin just clear of the old line/rim (xo-9..xo-5) is extended to the new line
    zs = np.zeros((H, W), bool)
    rowcol = {}
    for y in range(meet, 925):
        xs = np.array([x for x in np.where(front[y])[0] if y < y_top(x) - 4])
        if len(xs) == 0:
            continue
        rowcol[y] = np.median(B[y, int(xo[y]) - 12:int(xo[y]) - 4], 0)
    if rowcol:
        ks = sorted(rowcol)
        sm = ndi.gaussian_filter1d(np.array([rowcol[k] for k in ks]), 1.5, axis=0, mode='nearest')
        for k, c in zip(ks, sm):
            xs = np.array([x for x in np.where(front[k])[0] if k < y_top(x) - 4])
            Dest[k, xs] = c
            zs[k, xs] = True
    Dest[zs] += grain((H, W), 0.7)[zs]
    # (3b) the shadow terminator (lit skin -> mauve band) continued on its own line to the new arm line
    Lg1 = ndi.gaussian_filter(LB, 1.0)
    tp = []
    for y in range(904, 953, 2):
        r_ = Lg1[y, 760:int(xo[y]) - 5]
        c_ = [760 + i - 1 + (r_[i - 1] - 160) / (r_[i - 1] - r_[i]) for i in range(1, len(r_)) if r_[i - 1] >= 160 > r_[i]]
        if c_:
            tp.append((y, c_[-1]))
    tpy = np.array([p[0] for p in tp], float); tpx = np.array([p[1] for p in tp])
    pt = np.polyfit(tpy, tpx, 1)
    for _ in range(2):
        keep = np.abs(np.polyval(pt, tpy) - tpx) < 3
        pt = np.polyfit(tpy[keep], tpx[keep], 1)
    xt = lambda y: np.polyval(pt, y)
    # transition profile across the terminator (rows 905-925, horizontal offset s = x - xt)
    sb_ = np.arange(-8, 8.5, 0.5)
    acc = [[] for _ in sb_]
    for y in range(905, 926):
        for x in range(int(xt(y)) - 9, int(xt(y)) + 10):
            sv = x - xt(y)
            i = int(round((sv + 8) / 0.5))
            if 0 <= i < len(sb_):
                acc[i].append(LB[y, x])
    prof_t = np.array([np.median(a) if a else np.nan for a in acc])
    good_ = ~np.isnan(prof_t)
    prof_t = np.interp(sb_, sb_[good_], prof_t[good_])
    prof_t = ndi.gaussian_filter1d(prof_t, 1.0, mode='nearest')
    a_t = np.clip((prof_t[0] - prof_t) / max(prof_t[0] - prof_t[-1], 1), 0, 1)   # 0 lit .. 1 mauve
    mauve_ref = np.median(np.concatenate([B[y, int(xt(y)) + 4:int(xo[y]) - 5] for y in range(905, 925)]), 0)
    z3b = np.zeros((H, W), bool)
    for y in range(925, 976):
        xs_f = np.where(front[y])[0]
        if len(xs_f) == 0:
            continue
        x_lo = int(np.floor(xo[y])) - 6 if y in xo else xs_f.min()
        xs = [x for x in range(min(x_lo, xs_f.min()), xs_f.max() + 1) if y < y_top(x) - 4]
        lit = np.median(B[y, int(xt(y)) - 14:int(xt(y)) - 6], 0) if xt(y) - 14 < x_lo else \
            np.median(B[y, x_lo - 10:x_lo - 2], 0)
        if xt(y) + 5 < x_lo - 2:
            mv = np.median(B[y, int(xt(y)) + 5:x_lo - 2], 0)
        else:
            mv = mauve_ref
        for x in xs:
            a_ = np.interp(x - xt(y), sb_, a_t)
            Dest[y, x] = lit + a_ * (mv - lit)
            z3b[y, x] = True
    Dest[z3b] += grain((H, W), 0.7)[z3b]
    need |= z3b
    zs |= z3b
    vx = float(pt[0])
    z3c = np.zeros((H, W), bool)
    rowc = {}
    for y in range(976, 1100):
        if y not in xo or not front[y].any():
            continue
        a0 = int(np.floor(xo[y])) - 5
        xs = [x for x in range(a0, np.where(front[y])[0].max() + 1) if y < y_top(x) - 4]
        if not xs:
            continue
        rowc[y] = (xs, np.median(B[y, a0 - 4:a0 + 1], 0))
    if rowc:
        ks = sorted(rowc)
        sm = ndi.gaussian_filter1d(np.array([rowc[k][1] for k in ks]), 1.0, axis=0, mode='nearest')
        for k, c in zip(ks, sm):
            Dest[k, rowc[k][0]] = c
            z3c[k, rowc[k][0]] = True
    Dest[z3c] += grain((H, W), 0.7)[z3c]
    need |= z3c
    zs |= z3c
    log['waist'] = {'terminator_x_per_row': round(vx, 3), 'terminator_pts': len(tp),
                    'rows_mauve': [int(meet), 924], 'rows_terminator_copy': [925, 975],
                    'rows_extend': [976, int(max(np.where(z3c.any(1))[0])) if z3c.any() else None]}

    # ---------------------------------------------------------- (4) band: directional copy along the band slope
    z_band = np.zeros((H, W), bool)
    for y in range(990, 1115):
        for x in np.where(front[y])[0]:
            if y >= y_top(x) - 4 and y < y_low(x) - 1:
                z_band[y, x] = True
    knownb = ~(need | O | tab4 | ndi.binary_dilation(KR, iterations=6))
    z_band_m = np.zeros((H, W), bool)          # px whose copy path would cross the tab: membrane fill instead
    for y, x in zip(*np.where(z_band)):
        k = 1
        ok_ = False
        while k <= 24:
            sx, sy = x - k, y - slope_b * k
            iy = int(np.floor(sy)); t = sy - iy
            if tab4[iy, sx] or tab4[iy + 1, sx]:
                break
            if knownb[iy, sx] and knownb[iy + 1, sx]:
                Dest[y, x] = (1 - t) * B[iy, sx] + t * B[iy + 1, sx]
                ok_ = True
                break
            k += 1
        if not ok_:
            z_band_m[y, x] = True
    if z_band_m.any():
        band_rgb = np.median(B[1045:1080, 837:851].reshape(-1, 3), 0)
        Mb = np.zeros((H, W, 3)) + band_rgb + grain((H, W), 1.0)
        kb = knownb & ~tab4
        for x in range(780, 900):
            kb[:int(np.floor(y_top(x))) + 6, x] = False
            kb[int(np.floor(y_low(x))) - 1:, x] = False
        rb = membrane(np.where(kb[..., None], B - Mb, 0), kb, z_band_m, screen=0.01)
        Dest[z_band_m] = (Mb + rb)[z_band_m]
    log['zone_band_px'] = int(z_band.sum())
    log['zone_band_membrane_px'] = int(z_band_m.sum())

    # ---------------------------------------------------------- (5) hip denim: model + screened membrane
    z_hip = need & ~zb & ~z_top & ~z_lens & ~zs & ~z_band & (yy >= 1080)
    # model: dark denim base, the sheen streak joined through the covered rows, the pocket double line
    base_rgb = np.median(B[1150:1200, 760:790].reshape(-1, 3), 0)
    M = np.zeros((H, W, 3)) + base_rgb
    sheen_rgb = np.median(B[1110:1140, 815:831].reshape(-1, 3), 0)
    path = np.array([[1100, 822.0], [1130, 823.0], [1157, 816.0], [1178, 818.0], [1196, 824.0], [1212, 814.0]])
    Y, X = np.mgrid[0:H, 0:W]
    reg = (slice(1080, 1280), slice(770, 900))
    py = np.arange(1100, 1213)
    px = np.interp(py, path[:, 0], path[:, 1])
    dist = np.full((200, 130), 1e9)
    for yv, xv in zip(py, px):
        d = np.hypot(Y[reg] - yv, X[reg] - xv)
        dist = np.minimum(dist, d)
    amp = np.exp(-0.5 * (dist / 7.0) ** 2) * 0.85
    M[reg] = M[reg] + amp[..., None] * (sheen_rgb - base_rgb)
    # pocket line: centre y(x) continued from its visible part (x 790-818) with its own slope
    dk = []
    Lg = ndi.gaussian_filter(LB, 0.7)
    for x in range(790, 819):
        c = Lg[1140:1156, x]
        dk.append((x, 1140 + int(np.argmin(c))))
    pp = np.polyfit([d[0] for d in dk], [d[1] for d in dk], 1)
    # across-line profile relative to the local median, sampled at x 780-800 (outside the sheen)
    offs = np.arange(-4, 9)
    pr = np.zeros((len(offs), 3)); n = 0
    for x in range(780, 801):
        yc = np.polyval(pp, x)
        loc = np.median(B[int(yc) - 10:int(yc) + 14, x], 0)
        for j, o in enumerate(offs):
            yv = yc + o
            i0 = int(np.floor(yv)); t = yv - i0
            pr[j] += (1 - t) * B[i0, x] + t * B[i0 + 1, x] - loc
        n += 1
    pr /= n
    for x in range(812, 880):
        yc = np.polyval(pp, x)
        for o in range(-5, 10):
            y = int(np.floor(yc)) + o
            s = y - yc
            if offs[0] <= s <= offs[-1]:
                M[y, x] += np.array([np.interp(s, offs, pr[:, c]) for c in range(3)])
    # grain
    M += grain((H, W), 0.8)
    # band lower seam: the dark line where the hip meets the band. Its centre is traced on his-right's visible part
    # (x 790-838, outside the old arm), fitted, and drawn through the rebuilt columns with the across-line profile
    # sampled from the visible part (rule 6).
    Lg7b = ndi.gaussian_filter(LB, 0.7)
    Od = ndi.binary_dilation(O | KR, iterations=3)
    pts = []
    for x in range(770, 856):                    # B9.5: the fit runs through x 770-855
        yl = y_low(x)
        ys_ = np.arange(int(np.floor(yl)) - 3, int(np.floor(yl)) + 5)
        if Od[ys_[0] - 4:ys_[-1] + 5, x].any() or (TAB[0] - 2 <= x <= TAB[2] + 2):   # old arm; the tab's own outline
            continue
        v = Lg7b[ys_, x]
        i = int(np.argmin(v))
        if i == 0 or i == len(ys_) - 1:
            continue
        depth = 0.5 * (Lg7b[ys_[i] - 3, x] + Lg7b[ys_[i] + 3, x]) - v[i]
        if depth < 10:
            continue
        a_, b_, c_ = v[i - 1], v[i], v[i + 1]
        den = a_ - 2 * b_ + c_
        pts.append((x, ys_[i] - (0.5 * (c_ - a_) / den if den != 0 else 0.0), depth))
    P = np.array(pts)
    keep = np.ones(len(P), bool)
    for _ in range(3):
        psd = np.polyfit(P[keep, 0], P[keep, 1], 1)
        keep = np.abs(np.polyval(psd, P[:, 0]) - P[:, 1]) <= 1.5
    offs_d = np.arange(-4, 5)
    prd = np.zeros((len(offs_d), 3)); npd = 0
    for x, _, dp in P[keep]:
        x = int(x); yc = np.polyval(psd, x)
        top = B[int(round(yc)) - 5, x]; bot = B[int(round(yc)) + 5, x]
        for j, o in enumerate(offs_d):
            yv = yc + o
            i0 = int(np.floor(yv)); t = yv - i0
            prd[j] += (1 - t) * B[i0, x] + t * B[i0 + 1, x] - (top + (o + 5) / 10.0 * (bot - top))
        npd += 1
    prd /= max(npd, 1)
    prd -= prd[[0, -1]].mean(0)
    # the line is drawn with its own colour (median at its centre on the visible part) and the coverage profile
    # from the sampled across-line luma, so it keeps the same darkness on darker denim
    wl = np.clip(luma(prd) / luma(prd).min(), 0, 1)
    F_line = np.median(np.array([B[int(round(np.polyval(psd, x))), int(x)] for x, _, _ in P[keep]]), 0)
    for x in range(830, 890):
        yc = np.polyval(psd, x)
        for o in range(-5, 6):
            y = int(np.floor(yc)) + o
            s_ = y - yc
            if offs_d[0] <= s_ <= offs_d[-1]:
                w_ = float(np.interp(s_, offs_d, wl))
                M[y, x] = (1 - w_) * M[y, x] + w_ * F_line
    log['band_lower_seam'] = {'fit_y_eq_a*x+b': [round(float(psd[0]), 4), round(float(psd[1]), 1)],
                              'points': int(len(P)), 'points_kept': int(keep.sum()), 'x_range': [int(P[:, 0].min()), int(P[:, 0].max())],
                              'profile_rel_luma': [round(float(v), 1) for v in luma(prd)],
                              'line_rgb': F_line.round(1).tolist(), 'coverage': [round(float(v), 2) for v in wl]}
    # membrane: residual B - M on known hip denim next to the hole, screened so the model rules far from it
    knownh = ~(need | O | tab4 | Knew | ndi.binary_dilation(Kw & below, iterations=3)) & (yy >= 1080)
    # leave out skin (rips) and the band above its lower edge
    _, skinB = None, (B[..., 0] > 120) & (B[..., 0] - B[..., 2] > 18) & (LB > 85)
    knownh &= ~ndi.binary_dilation(skinB, iterations=2)
    for x in range(760, 900):
        knownh[:int(np.ceil(y_low(x))) + 2, x] = False
    res = np.where(knownh[..., None], B - M, 0)
    dom = z_hip.copy()
    r = membrane(res, knownh, dom, screen=0.02)
    Dest[z_hip] = (M + r)[z_hip]
    log['hip'] = {'px': int(z_hip.sum()), 'base_rgb': base_rgb.tolist(), 'sheen_rgb': sheen_rgb.tolist(),
                  'pocket_line_y_eq_a*x+b': [round(float(pp[0]), 3), round(float(pp[1]), 1)],
                  'pocket_profile_rel_luma': [round(float(v), 1) for v in luma(pr)]}

    # ---------------------------------------------------------- Z4: dark band below the old fingertips (B6)
    # rows 1299-1319 are a flat dark band (luma ~26) across the denim gradient that runs on above and below it.
    # Per column (x 795-832, the rip fringe at x < 795 is left alone; px under the new arm skipped) and only where
    # the band contrasts by 3 or more: rebuild it as the linear blend of the column means just above
    # (rows 1288-1297) and below (rows 1321-1334), plus the local grain; 2 px ramps at both edges.
    z4 = np.zeros((H, W), bool)
    LBf = luma(B)
    hp = LBf - ndi.median_filter(LBf, 3)
    gsd = float(np.r_[hp[1286:1295, 798:826].ravel(), hp[1324:1334, 798:826].ravel()].std())
    gz = grain((H, W), 1.0)
    gl = luma(gz)
    g_hp = (gl - ndi.median_filter(gl, 3))[1200:1400, 700:900].std()
    gz *= gsd / max(g_hp, 1e-6)                      # scale so its 3x3-median residual matches the denim's
    U = np.stack([B[1288:1298, x].mean(0) for x in range(W)])
    Dn = np.stack([B[1321:1335, x].mean(0) for x in range(W)])
    Us = U.copy(); Ds = Dn.copy()
    Us[795:833] = ndi.gaussian_filter1d(U[795:833], 1.0, axis=0, mode='nearest')
    Ds[795:833] = ndi.gaussian_filter1d(Dn[795:833], 1.0, axis=0, mode='nearest')
    z4cols = []
    for x in range(795, 833):
        con = luma(np.r_[B[1288:1299, x], B[1322:1335, x]]).mean() - luma(B[1300:1321, x]).mean()
        if abs(con) < 3:
            continue
        z4cols.append(x)
        for y in range(1297, 1321):
            if a_new[y, x] > 0:
                continue
            t = (y - 1297) / (1321 - 1297)
            R = (1 - t) * Us[x] + t * Ds[x] + gz[y, x]
            w = smoothstep((y - 1297) / 2.0) * (1 - smoothstep((y - 1318) / 2.0))
            Dest[y, x] = w * R + (1 - w) * B[y, x]
            z4[y, x] = w > 0
    log['z4'] = {'cols': [min(z4cols), max(z4cols)] if z4cols else [], 'px': int(z4.sum()), 'grain_sd': round(gsd, 2)}

    # ---------------------------------------------------------- grain match per rebuild zone (B9.5)
    # robust grain (1.4826 MAD of luma minus its 3x3 median) of each zone's visible part is brought to that of the
    # untouched his-right ring around it: extra fine grain where it is smoother, a pull toward the 3x3 median
    # where it is grainier
    def rstd(v):
        m_ = 1.4826 * float(np.median(np.abs(v - np.median(v))))
        return m_ if m_ > 0 else float(np.std(v))
    allz = zs | z_lens | zb | z_band | z_hip | z4 | need
    Kn = ndi.binary_dilation(a_new > 0, iterations=2)
    unit = grain((H, W), 1.0)
    ul = luma(unit)
    k_unit = rstd((ul - ndi.median_filter(ul, 3))[1000:1400, 750:950].ravel())
    log['grain_match'] = {}

    def zone_grain(img, zv_, lineD_):
        Lq = luma(np.clip(np.round(img), 0, 255))        # measured on the written (rounded) values
        return rstd((Lq - ndi.median_filter(Lq, 3))[zv_ & ~lineD_])

    for zname, zm in (('Z1_waist', zs | z_lens), ('Z2_band', z_band), ('Z3_hip', z_hip), ('Z4_dark_band', z4)):
        LDz = luma(np.clip(np.round(Dest), 0, 255))
        lineD = ndi.binary_dilation(np.abs(LDz - ndi.median_filter(LDz, 7)) > 12)
        zv = zm & (a_new < 0.01) & ~Kn
        if zv.sum() < 30:
            continue
        ring_ = ndi.binary_dilation(zv, iterations=10) & ~ndi.binary_dilation(zv, iterations=2) & ~allz & ~Kn & ~lineD
        r_ = rstd((LDz - ndi.median_filter(LDz, 3))[ring_])
        q_ = zone_grain(Dest, zv, lineD)
        act = 'none'
        D0 = Dest.copy()
        if q_ < 0.75 * r_:
            for sa in np.linspace(0.1, 3.0, 30):          # least added grain that reaches 0.78 of the ring
                Dest[zm] = (D0 + unit * sa)[zm]
                if zone_grain(Dest, zv, lineD) >= 0.78 * r_:
                    break
            act = 'add %.2f' % sa
        elif q_ > 1.25 * r_:
            med = np.stack([ndi.median_filter(D0[..., c], 3) for c in range(3)], -1)
            best = None
            for f_ in np.linspace(0.95, 0.1, 35):          # pull toward the 3x3 median: the factor closest to the ring
                Dest[zm] = (med + (D0 - med) * f_)[zm]
                e_ = abs(np.log(max(zone_grain(Dest, zv, lineD), 1e-3) / r_))
                if best is None or e_ < best[0]:
                    best = (e_, f_)
            Dest[zm] = (med + (D0 - med) * best[1])[zm]
            act = 'scale %.2f' % best[1]
            qb = zone_grain(Dest, zv, lineD)
            if not (0.8 * r_ <= qb <= 1.2 * r_):
                # rounding makes the pull jump past the ring's level: smooth the zone (sigma 1) and add back
                # fine grain at the amplitude whose rounded result is closest to the ring
                base_ = np.stack([ndi.gaussian_filter(D0[..., c], 1.0) for c in range(3)], -1)
                best = None
                curve = []
                for sa in np.linspace(0.0, 1.5, 31):
                    Dest[zm] = (base_ + unit * sa)[zm]
                    curve.append((round(float(sa), 2), round(zone_grain(Dest, zv, lineD), 3)))
                    e_ = abs(np.log(max(curve[-1][1], 1e-3) / r_))
                    if best is None or e_ < best[0]:
                        best = (e_, sa)
                Dest[zm] = (base_ + unit * best[1])[zm]
                act = 'smooth 1.0 + grain %.2f' % best[1]
                log.setdefault('grain_curve', {})[zname] = curve
        log['grain_match'][zname] = {'ring': round(r_, 2), 'zone_before': round(q_, 2),
                                     'zone_after': round(zone_grain(Dest, zv, lineD), 2), 'action': act}

    # ---------------------------------------------------------- seam tone (rule 5) and the back rim fade
    skinA = (Aw[..., 0] > 120) & (Aw[..., 0] - Aw[..., 2] > 18) & (luma(Aw) > 85)
    cols = np.arange(sxa, sxb + 1)
    dif = np.full((len(cols), 3), np.nan)
    for i, x in enumerate(cols):
        s0 = int(seam_y[x])
        up = B[s0 - 8:s0 - 2, x]
        dn = Aw[s0 + 2:s0 + 8, x]
        ok_up = (up[:, 0] > 120) & (up[:, 0] - up[:, 2] > 18) & (luma(up) > 150)
        ok_dn = (dn[:, 0] > 120) & (dn[:, 0] - dn[:, 2] > 18) & (luma(dn) > 150)
        if ok_up.sum() >= 3 and ok_dn.sum() >= 3 and fR[0] + 8 < x < 935:
            dif[i] = np.median(up[ok_up], 0) - np.median(dn[ok_dn], 0)
    good = ~np.isnan(dif[:, 0])
    for c in range(3):
        dif[~good, c] = np.interp(cols[~good], cols[good], dif[good, c])
    dif = ndi.gaussian_filter1d(dif, 6, axis=0, mode='nearest')
    dif = np.clip(dif, -6, 6)
    off = np.zeros((H, W, 3))
    for i, x in enumerate(cols):
        s0 = seam_y[x]
        ys_ = np.arange(int(s0) - 2, int(s0) + 50)
        f_ = 1 - smoothstep((ys_ - s0) / 45.0)
        off[ys_, x] = f_[:, None] * dif[i]
    # carry the offset a few px past the arm columns so the outline AA gets the same shift
    Aw = Aw + off * skinA[..., None]
    log['seam_tone_offset'] = {'median_rgb_applied_at_seam': [round(float(v), 1) for v in np.median(dif, 0)],
                               'max_abs': round(float(np.abs(dif).max()), 1), 'fade_rows': 45}
    # ---------------------------------------------------------- composite the new arm
    # interior: 3 px feather at the seam. Edge bands (the cel line, his-right's back rim and the lens side): on rows
    # seam..885 his-right's own lines and the warped new lines lie on the same columns (within 0.7 px), so his-right's
    # line/rim cross-fades into the new one over those rows instead of being cut at the seam.
    Y_EDGE = 885
    comp = Aw + (1 - aw[..., None]) * (Dest - Sw)      # matte transfer: line anti-alias re-matted on Dest
    comp = np.where((aw > 0)[..., None], comp, Dest)
    Wt = np.where(aw > 0, w_seam, 0.0)
    edge = np.zeros((H, W), bool)
    w_edge = np.zeros((H, W))
    for y in range(SEAM_Y0, Y_EDGE + 1):
        tf_, tb_ = maps[y][0], maps[y][1]
        xs_f = np.arange(int(tf_) - 8, int(np.ceil(tf_ + 4)) + 1)
        xs_b = np.arange(int(tb_) - 12, int(np.ceil(tb_)) + 9)
        for xs_ in (xs_f, xs_b):
            for x in xs_:
                s0 = seam_y[x]
                if y < s0 - 1.5:
                    continue
                edge[y, x] = True
                w_edge[y, x] = smoothstep((y - s0) / max(Y_EDGE - s0, 1))
    Wt = np.where(edge, w_edge, Wt)
    Base = np.where(edge[..., None], B, Dest)
    out = Wt[..., None] * comp + (1 - Wt[..., None]) * Base
    out = np.clip(np.round(out), 0, 255)
    log['edge_crossfade'] = {'rows': [SEAM_Y0, Y_EDGE], 'front_band': 'tf-8..tf+4', 'back_band': 'tb-12..tb+8'}

    # ---------------------------------------------------------- mask, write
    changed = np.any(out != B, -1)
    np.savez_compressed(work + '/fixarm_state.npz', need=need, O=O, Knew=Knew, a_new=a_new.astype(np.float32),
                        below=below, seam_y=seam_y, zb=zb, z_lens=z_lens, zs=zs, z_band=z_band, z_hip=z_hip,
                        Kw=Kw, changed_m=changed, z4=z4, Dest=np.clip(np.round(Dest), 0, 255).astype(np.uint8))
    res_img = out[:, ::-1].astype(np.uint8)
    # outside the arm/rebuild area keep the input bytes exactly
    Image.fromarray(res_img).save(p_out)
    log['changed_px'] = int(changed.sum())
    json.dump(log, open(work + '/fixarm_log.json', 'w'), indent=1, default=float)
    print(json.dumps(log, default=float)[:3000])


if __name__ == '__main__':
    main(*sys.argv[1:6])
