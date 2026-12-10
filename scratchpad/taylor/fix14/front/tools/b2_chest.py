"""bare chest = clothed image with the shirt taken off.
Outside the shirt mask S1 the bare uses the clothed pixels (hair ends, halos, arms, underbust strip, folds, neck).
Inside S1: one clean pale-skin layer, the body lines the bare needs, rim band on the shadow-side contour."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from shirt import shirt_masks, BOX
F = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front'
CX0, CY0, CX1, CY1 = 585, 395, 1125, 700          # working crop
NIP = [(724.0, 581.0), (919.5, 578.0)]
RIM = [(196, 222, 238), (171, 187, 202), (196, 216, 233)]


def crop(a):
    return a[CY0:CY1, CX0:CX1].copy()


def nconv(I, M, sig):
    m = M.astype(np.float32)
    num = cv2.GaussianBlur(I * m[..., None], (0, 0), sig)
    den = cv2.GaussianBlur(m, (0, 0), sig)
    return num / np.maximum(den, 1e-6)[..., None], den


def build(Bm, C):
    S0f, S1f, OUTf, SILf, DOUTf = shirt_masks(C)
    b, c = crop(Bm), crop(C)
    S1, OUT, SIL, DOUT = crop(S1f), crop(OUTf), crop(SILf), crop(DOUTf)
    H, W = S1.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X = xx + CX0; Y = yy + CY0
    gb, gc = L(b), L(c)
    silInk = SIL
    # untanned strips under the hems that the clothed image already shows: part of the rebuilt region
    grc0 = c[..., 1] / np.maximum(c[..., 0], 1)
    cand = ~S1 & ~OUT & ~dil(silInk, 1) & (grc0 > 0.765) & (gc > 164) & dil(S1, 16) & (c[..., 2] < c[..., 1] + 2)
    n, lab = cv2.connectedComponents(cand.astype(np.uint8), connectivity=4)
    touch = np.unique(lab[cand & dil(S1, 2)])
    strip = np.isin(lab, touch[touch > 0]) & cand
    # hem-ink pixels sandwiched between the shirt and a strip belong to the strip too
    k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    Rc = cv2.morphologyEx((S1 | strip).astype(np.uint8), cv2.MORPH_CLOSE, k3).astype(bool)
    strip |= Rc & ~S1 & ~OUT & ~silInk & dil(strip, 2)
    # ---- pale layer -------------------------------------------------------------------------
    grb = b[..., 1] / np.maximum(b[..., 0], 1)
    med = cv2.medianBlur(np.clip(gb, 0, 255).astype(np.uint8), 7).astype(np.float32)
    nipd = np.zeros((H, W), bool)
    for (nx, ny) in NIP:
        nipd |= np.hypot(X - nx, Y - ny) < 17
    validB = S1 & (grb > 0.76) & (gb > 165) & (b[..., 0] > 200) & ~dil(gb < 175, 3) & ~dil(gb < med - 4, 1) \
        & ~dil(silInk, 12) & ~nipd & ~dil(~S1, 1)
    grc = c[..., 1] / np.maximum(c[..., 0], 1)
    validC = strip & ~dil(~strip & ~S1, 1) & ~dil(gc < 150, 2)
    M = validB | validC
    I = np.where(validB[..., None], b, c)
    F0 = nc_fill(I, ~M, valid=M)
    Wt = M.astype(np.float32) + 0.12
    num = cv2.GaussianBlur(F0 * Wt[..., None], (0, 0), 8.0); den = cv2.GaussianBlur(Wt, (0, 0), 8.0)
    P = num / den[..., None]
    return dict(b=b, c=c, S1=S1, OUT=OUT, silInk=silInk, DOUT=DOUT, strip=strip, P=P, validB=validB, validC=validC, X=X, Y=Y)



LINE1 = [(722.5, 529.0), (718.0, 534.0), (714.0, 538.2), (710.4, 542.2), (707.0, 546.2), (703.8, 550.2), (700.8, 554.2),
         (697.7, 558.2), (694.9, 562.2), (692.2, 566.2), (689.7, 570.2), (687.5, 574.2), (685.6, 578.2), (684.0, 582.2),
         (682.6, 586.2), (681.4, 590.2), (680.4, 594.2), (679.6, 598.2), (679.1, 602.2), (678.8, 606.2), (678.8, 610.2),
         (679.1, 614.2), (679.5, 618.2), (680.1, 622.2), (680.8, 626.2), (681.8, 630.2), (683.0, 634.2), (684.8, 638.2)]
LINE_A = [(1001.8, 539.5), (998.8, 543.5), (996.0, 548.0), (994.0, 553.0), (993.3, 558.0), (993.8, 563.0), (994.6, 568.0),
          (995.3, 574.0), (996.1, 580.0), (997.0, 586.0), (997.9, 592.0), (998.6, 598.0), (999.2, 604.0), (999.6, 610.0),
          (999.5, 614.0), (999.3, 617.0)]
LINE_A2 = [(999.4, 612.0), (999.3, 617.0), (1000.4, 621.5), (1001.9, 626.0), (1003.0, 634.0), (1003.8, 638.0)]
LINE_A3 = [(999.6, 613.0), (998.6, 617.5), (996.9, 621.8), (995.0, 626.0), (992.5, 634.0), (990.9, 638.0), (989.3, 642.0),
           (987.5, 646.0), (985.6, 650.0), (983.5, 654.0), (981.8, 658.0), (979.7, 662.0), (978.4, 666.0),
           (976.72, 670.0), (975.44, 674.0), (973.72, 678.0), (972.43, 682.0), (970.74, 686.0)]
LINE_B = [(994.0, 553.2), (991.6, 556.6), (988.0, 559.2), (984.0, 561.9), (980.6, 565.6), (978.0, 571.5), (977.2, 577.0), (976.9, 583.0),
          (976.6, 589.0), (976.1, 594.5), (975.3, 599.5), (974.2, 604.0), (972.7, 608.5), (970.8, 613.0), (968.4, 617.5),
          (965.5, 622.0), (962.0, 626.3), (958.0, 630.3), (953.6, 634.0), (948.8, 637.5)]


def _c(pts):
    return [(x + 0.5, y + 0.5) for x, y in pts]


LINE1, LINE_A, LINE_A2, LINE_A3, LINE_B = _c(LINE1), _c(LINE_A), _c(LINE_A2), _c(LINE_A3), _c(LINE_B)
NIP = _c(NIP)


def ss_grid(box, ss=4):
    x0, y0, x1, y1 = box
    xs = (np.arange((x1 - x0) * ss) + 0.5) / ss + x0; ys = (np.arange((y1 - y0) * ss) + 0.5) / ss + y0
    return np.meshgrid(xs, ys)


def down(a, ss=4):
    h, w = a.shape[0] // ss, a.shape[1] // ss
    return a.reshape(h, ss, w, ss, *a.shape[2:]).mean((1, 3))


def rim_cols_at(d, w, cols):
    """colour per subsample for a rim band of width w starting at depth 0; nan-free; returns (col, inband)."""
    l0, m, l1 = [np.array(q, np.float32) for q in cols]
    col = np.where((d < 1.1)[..., None], l0, np.where((d > w - 1.2)[..., None], l1, m))
    return col, (d >= 0) & (d < w)


def compose(D, nip=True, model=None):
    b, c, S1, OUT, silInk, P = D['b'], D['c'], D['S1'], D['OUT'], D['silInk'], D['P']
    strip, DOUT = D['strip'], D['DOUT']
    R = S1 | strip
    X, Y = D['X'], D['Y']
    H, W = S1.shape
    gc = L(c)
    if model is not None:
        P = model(P, X, Y)
    ss = 4
    box = (CX0, CY0, CX1, CY1)
    # ---- silhouette ink coverage (from the clothed line) and depth inside it ------------------
    fab = S1 & (gc > 140) & ~dil(gc < 100, 2)
    Lf = L(nc_fill(c, ~fab, valid=fab))
    a_sil = np.where(silInk, 1.0, np.clip((Lf - gc) / np.maximum(Lf - 14, 1), 0, 1))
    # local outline width, sampled where the outline's inner edge is clean, carried over the junctions
    ink_c = gc < 100
    Ein = ink_c & dil(silInk, 2) & dil(~ink_c & R & (gc > 140), 1) & (DOUT <= 5.5)
    num = cv2.GaussianBlur(np.where(Ein, DOUT, 0).astype(np.float32), (0, 0), 6.0)
    den = cv2.GaussianBlur(Ein.astype(np.float32), (0, 0), 6.0)
    Wl = np.where(den > 1e-3, num / np.maximum(den, 1e-6), 3.6)
    cap = np.clip(Wl + 1.0 - DOUT, 0, 1)
    D['cap'] = cap
    # (junctions where garment lines met the outline are re-inked explicitly below)
    a_sil = np.where(dil(silInk, 2) & (R | silInk), a_sil, 0).astype(np.float32)
    a_rim = np.where(DOUT <= 4.8, np.minimum(a_sil, cap), 0).astype(np.float32)
    A4 = cv2.resize(a_rim, (W * ss, H * ss), interpolation=cv2.INTER_LINEAR)
    m4 = A4 > 0.5
    d4 = cv2.distanceTransform((~m4).astype(np.uint8), cv2.DIST_L2, 5) / ss
    Xs, Ys = ss_grid(box, ss)
    # image-left rim width: full on the arm side, tapering out along the shoulder top
    w4 = 6.5 * np.clip((742 - Xs) / 52.0, 0, 1) ** 0.8
    col4, inb = rim_cols_at(d4, w4, RIM)
    P4 = cv2.resize(P, (W * ss, H * ss), interpolation=cv2.INTER_NEAREST)
    lay4 = np.where(inb[..., None], col4, P4)
    # ---- rim on the breast side of LINE1 (continues the clothed torso rim upward, tapering out) ----
    lb = (660, 520, 740, 660)
    sd_l, tp, Lt = curve_field(LINE1, lb, ss=ss)
    sd = np.full(Xs.shape, 99.0, np.float32)
    sd[(lb[1] - CY0) * ss:(lb[3] - CY0) * ss, (lb[0] - CX0) * ss:(lb[2] - CX0) * ss] = sd_l
    hw = 2.1
    dl = -sd - hw                       # breast side = right of a downward curve = negative sd
    w1 = 6.0 * np.clip((Ys - 560) / 55.0, 0, 1) ** 1.2
    col1, inb1 = rim_cols_at(dl, w1, [(204, 208, 220), (190, 198, 210), (198, 201, 210)])
    inb1 &= (sd < 0)
    lay4 = np.where(inb1[..., None], col1, lay4)
    nonink = (~m4).astype(np.float32)
    lay = (down(lay4 * nonink[..., None]) / np.maximum(down(nonink), 1e-3)[..., None])
    # ---- assemble: outside S1 = clothed; inside = layer; ink edge recomposed -------------------
    out = np.where(R[..., None], lay, c)
    near_sil = R & dil(silInk, 2)
    out[near_sil] = (INK * a_sil[near_sil, None] + lay[near_sil] * (1 - a_sil[near_sil, None]))
    # dark-red trim pixels caught inside the outline: ink up to the outline width, skin beyond
    redsil = silInk & (c[..., 0] - c[..., 1] > 40) & dil(R, 3)
    out[redsil] = INK * cap[redsil, None] + lay[redsil] * (1 - cap[redsil, None])
    # ---- garment edge -> tan line: the hem ink's coverage becomes pale skin -----------------------
    skin = ~R & ~dil(R, 2) & (gc > 120) & ~dil(OUT, 2) & ~dil(silInk, 1) & (c[..., 2] < c[..., 1])
    Tf = nc_fill(c, ~skin, valid=skin); Ls = L(Tf)
    # (a) hem ink directly against tan skin: the ink's coverage becomes pale skin
    edge = (dil(S1, 2) & ~R & ~silInk & ~dil(OUT, 1)) | (S1 & dil(~R & ~silInk & ~OUT, 1) & ~near_sil)
    a_h = np.clip((Ls - gc) / np.maximum(Ls - 14, 1), 0, 1)
    out[edge] = c[edge] + a_h[edge, None] * (lay[edge] - INK)
    # (b) strip -> tan step (a colour edge in the clothed image): keep its exact position, pale side = layer
    e2 = (dil(strip, 2) & ~R & ~edge & ~silInk & ~dil(OUT, 1) & (gc > 120)) | (strip & dil(~R & ~OUT & ~silInk, 1))
    Lp = L(lay)
    f = np.clip((gc - Ls) / np.maximum(Lp - Ls, 4), 0, 1)
    out[e2] = lay[e2] * f[e2, None] + Tf[e2] * (1 - f[e2, None])
    # ---- body lines --------------------------------------------------------------------------
    sh = (H, W)
    def scov(pts, wf):
        pts2 = [(x - CX0, y - CY0) for x, y in pts]
        return stroke_cov(sh, pts2, wf)
    cov1 = scov(LINE1, taper(4.2, a=0.32, b=0.0, wmin=0.35, pw=0.85))
    covA = scov(LINE_A, taper(4.4, a=0.30, b=0.0, wmin=0.3, pw=0.85))
    covA2 = scov(LINE_A2, taper(4.2, a=0.0, b=0.0))
    covA3 = scov(LINE_A3, taper(4.6, a=0.30, b=0.0, wmin=0.4, pw=0.8))
    covB = scov(LINE_B, taper(4.0, a=0.18, b=0.0, wmin=1.2, pw=0.9))
    out = clean_beside(out, LINE_A3[5:-2], (960, 628, 1004, 678), r=5.0, band=4.0)
    cov = np.maximum.reduce([cov1, covA, covA2, covA3, covB])
    out = paint(out, cov, INK)
    for J in JUNCTIONS:
        rim = dict(w=6.5, cols=RIM) if J['name'] == 'L-sleeve' else None
        out = junction(out, c, J, rim)
    if nip:
        for (nx, ny) in NIP:
            out = np.where(R[..., None], areola(out, X, Y, nx, ny), out)
    out = np.where((R | ~R)[..., None], clavicles(out, X, Y), out)
    D['P2'] = P
    return out


BREASTS = [dict(c=(733.0, 586.0), r=(58.0, 63.0)), dict(c=(911.0, 585.0), r=(68.0, 64.0))]
LIGHT = np.array([0.28, -0.50, 0.82]); LIGHT = LIGHT / np.linalg.norm(LIGHT)


def breast_model(P, X, Y, k_shadow=0.085, k_hi=0.035):
    """same soft form shading on both breasts: lambert on an ellipsoid, faded out toward the chest, plus a soft
    highlight where the surface faces the light. Multiplicative, so the pale base tone is kept."""
    out = P.copy()
    tint = np.array([0.95, 0.90, 0.895], np.float32)        # shadow goes slightly pinker
    for bb in BREASTS:
        (cx, cy), (rx, ry) = bb['c'], bb['r']
        u = (X + 0.5 - cx) / rx; v = (Y + 0.5 - cy) / ry
        r2 = u * u + v * v
        nz = np.sqrt(np.clip(1 - r2, 0, 1))
        lam = u * LIGHT[0] + v * LIGHT[1] + nz * LIGHT[2]
        fade = np.clip((1.12 - np.sqrt(r2)) / 0.34, 0, 1); fade = fade * fade * (3 - 2 * fade)
        sh = np.clip(0.80 - lam, 0, None) / 0.8 * fade                # 0 on the lit face, ~1 at the far edge
        hu, hv = LIGHT[0] * 0.75, LIGHT[1] * 0.75
        hi = np.exp(-(((u - hu) ** 2 + (v - hv) ** 2) / (2 * 0.24 ** 2))) * fade
        mul = 1 - k_shadow * sh[..., None] * (1 + (1 - tint) * 4)
        out = out * mul
        out = out + (np.array([252, 226, 204], np.float32) - out) * (k_hi * 3.0 * hi)[..., None]
    return out


def areola(img, X, Y, cx, cy, ra=10.5):
    """soft pinkish-brown areola disc with a small raised nipple (light from the upper right)."""
    out = img.copy()
    ss = 4
    def cov_disc(px, py, rr, soft):
        acc = np.zeros(X.shape, np.float32)
        for i in range(ss):
            for j in range(ss):
                d = np.hypot(X + (i + 0.5) / ss - px, Y + (j + 0.5) / ss - py)
                acc += np.clip((rr - d) / soft + 0.5, 0, 1)
        return acc / ss / ss
    d = np.hypot(X + 0.5 - cx, Y + 0.5 - cy)
    # areola: soft edge over ~3 px, slightly deeper toward the centre (no ring)
    a = np.clip((ra + 0.8 - d) / 3.2, 0, 1); a = a * a * (3 - 2 * a)
    col = np.array([221, 152, 130], np.float32)
    deep = np.clip(1 - d / ra, 0, 1)
    colA = col[None, None, :] - deep[..., None] * np.array([8, 12, 10], np.float32)
    out = out * (1 - 0.82 * a[..., None]) + colA * (0.82 * a[..., None])
    # nipple: small raised nub, soft shadow below-left, darker lower-left half, tiny highlight upper-right
    rn = 3.4
    shd = cov_disc(cx - 0.6, cy + 1.3, rn + 0.6, 1.6)
    out = out * (1 - 0.22 * shd[..., None]) + np.array([150, 82, 70], np.float32) * (0.22 * shd[..., None])
    nub = cov_disc(cx, cy, rn, 1.0)
    t = np.clip(((X + 0.5 - cx) * 0.6 - (Y + 0.5 - cy) * 0.8) / rn * 0.5 + 0.5, 0, 1)[..., None]
    ncol = np.array([182, 100, 88], np.float32) * (1 - t) + np.array([214, 136, 118], np.float32) * t
    out = out * (1 - nub[..., None]) + ncol * nub[..., None]
    hl = cov_disc(cx + 1.1, cy - 1.2, 1.1, 1.0)
    out = out * (1 - 0.55 * hl[..., None]) + np.array([246, 204, 188], np.float32) * (0.55 * hl[..., None])
    return out


CLAV_R = [(948.0, 459.4), (956.0, 457.6), (963.5, 456.4), (972.0, 455.0), (982.0, 453.4), (992.0, 452.4), (1002.0, 452.2),
          (1011.0, 452.8), (1018.0, 453.8)]
CLAV_L = [(772.0, 470.8), (764.0, 469.8), (757.0, 468.9), (749.0, 468.0), (740.0, 467.4), (730.0, 467.3), (721.0, 467.9),
          (713.0, 469.0)]
CLAV_R, CLAV_L = _c(CLAV_R), _c(CLAV_L)


def clavicles(img, X, Y):
    out = img.copy(); sh = img.shape[:2]
    for pts, w0 in ((CLAV_R, 1.6), (CLAV_L, 1.4)):
        p2 = [(x - CX0, y - CY0) for x, y in pts]
        cov = stroke_cov(sh, p2, lambda t, w0=w0: np.maximum(w0 * (1 - t) ** 0.9, 0.25))
        op = lambda t: 1.0
        # fade the line out along its length (it starts on the existing dark clavicle)
        Cv = catmull(p2, 40)
        dd = np.hypot(X - CX0 + 0.0 - Cv[:, 0][:, None, None].mean() * 0, 0)  # placeholder (unused)
        fade = np.zeros(sh, np.float32)
        xs = np.array([p[0] for p in p2]); ord_ = np.argsort(xs)
        tt = np.linspace(0, 1, len(p2))
        fx = np.interp(X - CX0 + 0.5, xs[ord_], tt[ord_])
        fade = np.clip(1.15 - fx, 0, 1) ** 1.3
        out = paint(out, cov * fade * 0.85, (96, 52, 40))
        # soft form shadow just under the bone
        p3 = [(x, y + 3.2) for x, y in p2]
        cs = cv2.GaussianBlur(stroke_cov(sh, p3, lambda t: np.full_like(t, 4.0)), (0, 0), 1.6)
        out = out * (1 - (0.06 * cs * fade)[..., None]) + np.array([196, 128, 104], np.float32) * (0.06 * cs * fade)[..., None]
    return out


def inner_edge_scan(prof, start, step, lin):
    """walk from the outside across the dark core; return the sub-pixel position where L rises past the midpoint."""
    n = len(prof); i = start; seen = False
    while 0 <= i < n:
        if prof[i] < 60: seen = True
        elif seen:
            mid = (lin + 14) / 2.0
            if prof[i] >= mid:
                j = i - step; a, b = prof[j], prof[i]
                f = (mid - a) / max(b - a, 1e-3)
                return j + step * f + 0.5          # pixel-centre coordinates -> edge coordinate
        i += step
    return np.nan


def junction(out, c, J, rim=None):
    """Re-ink the inner edge of an outline across a junction where a garment line used to meet it.
    J: orient 'v' (per row) / 'h' (per column), lo..hi scan range, core (a, b), outer start coordinate, inside sign."""
    gc = L(c); go = L(out)
    orient, (lo, hi), (ca, cb), (pa, pb), sgn = J['orient'], J['range'], J['core'], J['span'], J['sign']
    ss_, es = [], []
    for s_ in range(lo, hi):
        if ca <= s_ < cb: continue
        prof = gc[s_ - CY0, pa - CX0:pb - CX0] if orient == 'v' else gc[pa - CY0:pb - CY0, s_ - CX0]
        lin = float(np.median(prof[-3:] if sgn > 0 else prof[:3]))
        start = 0 if sgn > 0 else len(prof) - 1
        e = inner_edge_scan(prof, start, sgn, lin)
        if not np.isnan(e): ss_.append(s_); es.append(pa + e)
    ss_ = np.array(ss_, float); es = np.array(es, float)
    pfit = np.polyfit(ss_, es, 2)
    res = es - np.polyval(pfit, ss_)
    print('junction', J['name'], 'fit rms %.2f' % np.sqrt((res ** 2).mean()), 'n', len(ss_))
    for s_ in range(ca, cb):
        e = np.polyval(pfit, s_)
        far = int(round(e + sgn * 10))
        # garment-red pixels caught inside the line itself become ink
        for k in range(-5, -1):
            p = int(np.floor(e)) + sgn * k
            yy, xx = (s_ - CY0, p - CX0) if orient == 'v' else (p - CY0, s_ - CX0)
            px = out[yy, xx]
            if px[0] - px[1] > 70 and px.mean() < 150: out[yy, xx] = INK
        for k in range(-1, 9):
            p = int(np.floor(e)) + sgn * k
            # ink coverage of pixel [p, p+1]
            covk = np.clip(e - p, 0, 1) if sgn > 0 else np.clip(p + 1 - e, 0, 1)
            if orient == 'v':
                yy, xx = s_ - CY0, p - CX0; inside = out[yy, far - CX0]
            else:
                yy, xx = p - CY0, s_ - CX0; inside = out[far - CY0, xx]
            col = inside
            if rim is not None:
                sub = (p + (np.arange(4) + 0.5) / 4 - e) * sgn
                cl, inb = rim_cols_at(sub, np.full(4, rim['w']), rim['cols'])
                col = (np.where(inb[:, None], cl, inside[None, :])).mean(0)
            out[yy, xx] = INK * covk + col * (1 - covk)
    return out


JUNCTIONS = [
    dict(name='L-sleeve', orient='v', range=(540, 606), core=(557, 594), span=(640, 672), sign=+1),
    dict(name='R-sleeve', orient='v', range=(510, 600), core=(524, 580), span=(1066, 1090), sign=-1),
    dict(name='L-collar', orient='h', range=(726, 778), core=(740, 765), span=(442, 470), sign=+1),
    dict(name='R-collar', orient='h', range=(950, 1008), core=(962, 994), span=(430, 452), sign=+1),
]


def clean_beside(out, pts, box, r=3.2, band=5.0):
    """repaint the pixels within r of a curve from each side's own clean pixels (r..r+band away), so a new stroke
    over it gets clean anti-aliasing on both sides."""
    sd, tp, Lt = curve_field(pts, box, ss=1)
    x0, y0, x1, y1 = box
    sub = out[y0 - CY0:y1 - CY0, x0 - CX0:x1 - CX0]
    res = sub.copy()
    for sg in (+1, -1):
        side = (sd * sg) > 0
        hole = side & (np.abs(sd) < r)
        valid = side & (np.abs(sd) >= r) & (np.abs(sd) < r + band) & (tp > 0.0) & (tp < 1.0)
        f = nc_fill(sub, ~valid, valid=valid)
        res[hole] = f[hole]
    out[y0 - CY0:y1 - CY0, x0 - CX0:x1 - CX0] = res
    return out


def place(Bm, sub):
    out = Bm.copy(); out[CY0:CY1, CX0:CX1] = sub; return out


if __name__ == '__main__':
    Bm = load(F + '/work/b_s1.png'); C = load(F + '/work/c_s10.png')
    D = build(Bm, C)
    out = place(Bm, compose(D, model=breast_model))
    save(out, F + '/work/b_t2.png')
