import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
F = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front'


def waistband_top(C, xs, y0=990, y1=1045):
    """first dark row of the shorts' top outline per column (None if not clean)."""
    g = L(C); out = []
    for x in xs:
        col = g[y0:y1, x]; v = None
        for i in range(3, len(col)):
            if col[i] < 70 and col[i - 1] > 120: v = y0 + i; break
        out.append(v)
    return out


def band_curve(C, x0, x1, fitx, off=19.0, deg=2):
    xs = list(range(fitx[0], fitx[1] + 1))
    wb = waistband_top(C, xs)
    X = np.array([x for x, v in zip(xs, wb) if v is not None], float)
    Y = np.array([v for v in wb if v is not None], float)
    p = np.polyfit(X, Y, deg)
    # reject outliers and refit
    r = Y - np.polyval(p, X); k = np.abs(r) < 2.0
    p = np.polyfit(X[k], Y[k], deg)
    px = np.arange(x0, x1 + 1, 6, dtype=float)
    return [(x + 0.5, np.polyval(p, x) - off) for x in px], p


def inner_edge(C, y, xa, xb):
    """sub-pixel x of the inner (right) edge of the first ink run in [xa,xb)."""
    a = np.clip((150 - L(C)[y, xa:xb]) / 130.0, 0, 1)
    i = int(np.argmax(a > 0.5))
    j = i + int(np.argmax(a[i:] < 0.5))
    fr = (a[j - 1] - 0.5) / max(a[j - 1] - a[j], 1e-6)
    return xa + (j - 1) + 0.5 + fr


def rim_rows(img, ys, e, rw, cols, wclear, ramp_top=6, ramp_bot=0):
    """rim band on the skin side (+x) of a left-side outline whose inner edge is e[i] at row ys[i]."""
    out = img.copy(); W = img.shape[1]
    l0, mid, l1 = [np.array(q, np.float32) for q in cols]
    n = len(ys); t = np.ones(n)
    if ramp_top: t[:ramp_top] = np.linspace(0, 1, ramp_top + 1)[1:]
    if ramp_bot: t[-ramp_bot:] = np.linspace(1, 0, ramp_bot + 1)[:-1]
    ss = 8; xs_all = np.arange(W) + 0.5
    g0 = L(img)
    for i, y in enumerate(ys):
        rel = xs_all - e[i]
        clr = (rel > -0.5) & (rel < wclear)
        far = (rel >= wclear) & (rel < wclear + 3)
        row = out[y].copy()
        # per-pixel: the skin colour of the same row further in (keeps horizontal tone boundaries)
        row[clr] = img[y, far].mean(0)
        lo = int(e[i]) - 1; hi = int(e[i] + rw[i]) + 2
        for x in range(lo, hi):
            sub = x + (np.arange(ss) + 0.5) / ss
            dd = sub - e[i]
            inb = (dd >= 0) & (dd < rw[i])
            if not inb.any(): continue
            cc = np.where((dd < 1.0)[:, None], l0, np.where((dd > rw[i] - 1.2)[:, None], l1, mid))
            a = inb.mean()
            row[x] = row[x] * (1 - a) + cc[inb].mean(0) * a
        # warm transition pixel just past the band
        xw = int(e[i] + rw[i])
        fw = (e[i] + rw[i]) - xw
        ai = np.clip((150 - g0[y]) / 130.0, 0, 1)
        near = (rel > -2.5) & (rel < 1.5)
        row[near] = row[near] * (1 - ai[near, None]) + INK * ai[near, None]
        out[y] = img[y] * (1 - t[i]) + row * t[i]
    return out


def waist_left(C):
    g = L(C)
    ink = dil(g < 110, 1)
    # 1. band top as one smooth curve parallel to the waistband (band is 19 px everywhere else)
    pts, p = band_curve(C, 612, 760, (618, 750))
    box = (600, 960, 770, 1030)
    out, SD = reedge(C, pts, box, r=4.5, soft=0.7, src_w=6, protect=ink, validA=~ink, validB=~ink, ramp_t=0.05)
    # 2. rim band continues down to the waistband at its full width
    ys = np.arange(952, 1003)
    e = np.array([inner_edge(C, y, 596, 640) if y <= 994 else np.nan for y in ys])
    k = ~np.isnan(e)
    pe = np.polyfit(ys[k][-30:], e[k][-30:], 2)
    e[~k] = np.polyval(pe, ys[~k])
    e = smooth1d(e, 1.5)
    rw = np.full(len(ys), 8.0)
    cols = ((193, 218, 236), (190, 211, 231), (192, 207, 224))
    out = rim_rows(out, ys, e, rw, cols, wclear=10.5, ramp_top=8)
    # the shorts' outline is in front: everything from its top edge down stays as it was
    wbt = np.full(C.shape[1], 9999)
    for x in range(596, 640):
        col = g[990:1030, x]
        for i in range(1, 40):
            if col[i] < 70 and col[i - 1] >= 70: wbt[x] = 990 + i; break
    yy = np.arange(C.shape[0])[:, None]
    keep = yy >= wbt[None, :]
    out[keep] = C[keep]
    edge = (yy == wbt[None, :] - 1)
    a = np.clip((150 - g) / 130.0, 0, 1)
    out[edge] = out[edge] * (1 - a[edge, None]) + INK * a[edge, None]
    return out


VL = [(921.5, 937.5), (917.0, 942.5), (912.0, 948.0), (906.5, 954.5), (902.5, 960.0), (898.5, 965.5),
      (894.5, 971.0), (890.5, 976.5), (887.0, 981.5), (883.8, 986.5), (881.0, 991.0), (879.0, 995.0)]


def vline_right(C):
    g = L(C)
    H, W = g.shape
    # 1. erase the whole old stroke (incl. the forked tail across the band)
    cor = np.zeros((H, W), np.float32)
    poly = VL + [(876.0, 1000.0), (871.5, 1006.0), (867.0, 1012.0), (864.0, 1017.5)]
    Cv = catmull(poly, 30)
    X, Y = np.meshgrid(np.arange(840, 935) + 0.5, np.arange(930, 1022) + 0.5)
    best = np.full(X.shape, 99.0)
    for i in range(len(Cv) - 1):
        p_, q_ = Cv[i], Cv[i + 1]; d = q_ - p_; L2 = d @ d
        u = np.clip(((X - p_[0]) * d[0] + (Y - p_[1]) * d[1]) / L2, 0, 1)
        best = np.minimum(best, np.hypot(X - p_[0] - u * d[0], Y - p_[1] - u * d[1]))
    dist = np.full((H, W), 99.0); dist[930:1022, 840:935] = best
    wbx = np.arange(W); wb = np.polyval(band_curve(C, 840, 990, (836, 985))[1], wbx)
    above_wb = np.arange(H)[:, None] < (wb[None, :] - 1.5)
    corr = (dist < 4.5) & above_wb
    est = nc_fill(C, corr, valid=~corr & (g > 120))
    mask = corr & (g < L(est) - 4)
    out = erase(C, mask, grow=1, valid=~dil(mask, 1) & (g > 120) & above_wb, feather=0.6)
    # 2. band top on this side as one smooth curve
    pts, p = band_curve(C, 836, 988, (836, 985))
    g2 = L(out); ink = dil(g2 < 110, 1)
    out, SD = reedge(out, pts, (830, 960, 1000, 1030), r=4.5, soft=0.7, src_w=6, protect=ink, validA=~ink, validB=~ink,
                     ramp_t=0.05)
    # 3. one tapered crease ending just above the band
    cov = stroke_cov((H, W), VL, taper(1.9, a=0.30, b=0.22, wmin=0.25, pw=0.9))
    out = paint(out, cov, (40, 9, 4))
    return out




def nub(C):
    out = C.copy()
    hair = C[852, 950].copy()
    for (x, y) in [(946, 852), (946, 853), (947, 853)]:
        out[y, x] = hair
    out[852, 945] = 0.75 * C[852, 945] + 0.25 * hair
    return out


SPIRE_L = [(782.5, 1216.0), (782.5, 1205.5), (784.6, 1202.0), (787.8, 1198.6), (789.3, 1193.0), (790.3, 1188.0),
           (791.6, 1182.5), (793.2, 1178.6)]
SPIRE_R = [(810.3, 1216.0), (810.3, 1205.5), (807.8, 1202.0), (804.6, 1198.6), (803.1, 1193.0), (802.1, 1188.0),
           (800.8, 1182.5), (799.2, 1178.6)]


def spire(C, w=4.2):
    """crotch: the shorts' two hems meet in one pointed arch (no bulb, no neck, sloped shoulders)."""
    g = L(C); H, W = g.shape
    x0, y0, x1, y1 = 774, 1166, 820, 1212
    pts = SPIRE_L + [(796.2, 1176.2)] + SPIRE_R[::-1]
    cv_ = catmull(pts, 24)
    ss = 4
    poly = np.round((cv_ - [x0, y0]) * ss).astype(np.int32)
    inside = np.zeros(((y1 - y0) * ss, (x1 - x0) * ss), np.uint8)
    cv2.fillPoly(inside, [poly], 1)
    dout = cv2.distanceTransform((1 - inside).astype(np.uint8), cv2.DIST_L2, 5) / ss
    din = cv2.distanceTransform(inside, cv2.DIST_L2, 5) / ss
    sd = np.where(inside > 0, -din, dout)          # >0 outside the gap
    # sources
    sub = C[y0:y1, x0:x1]; gs = g[y0:y1, x0:x1]
    R, G_, B = sub[..., 0], sub[..., 1], sub[..., 2]
    denim = (B > R + 8) & (gs > 62)
    bgpix = (np.abs(R - B) < 8) & (gs > 185)
    den_f = nc_fill(sub, ~denim, valid=denim)
    bg_f = nc_fill(sub, ~bgpix, valid=bgpix)
    up = lambda a: np.repeat(np.repeat(a, ss, 0), ss, 1)
    col = np.where((sd <= 0)[..., None], up(bg_f), np.where((sd < w)[..., None], INK, up(den_f)))
    pix = col.reshape(y1 - y0, ss, x1 - x0, ss, 3).mean((1, 3))
    sdp = sd.reshape(y1 - y0, ss, x1 - x0, ss).mean((1, 3))
    # what to repaint: the new gap + its ink band + the old spire outline, only above the walls
    yy, xx = np.mgrid[y0:y1, x0:x1]
    old_ink = (gs < 150) & (xx >= 783) & (xx < 809) & (yy >= 1174) & (yy < 1204)
    reg = ((sdp < w + 1.2) | old_ink) & (yy >= 1172) & (yy < 1206)
    # never touch the hem/wall outlines outside the spire's column
    reg &= ~((gs < 150) & ((xx < 783) | (xx >= 809)))
    wgt = reg.astype(np.float32) * np.clip((1206 - yy) / 2.0, 0, 1) * np.clip((yy - 1171) / 2.0, 0, 1)
    out = C.copy()
    out[y0:y1, x0:x1] = sub * (1 - wgt[..., None]) + pix * wgt[..., None]
    return out


BAND_LO = [(874.0, 1172.8), (862.0, 1176.8), (850.0, 1181.8), (840.0, 1186.3), (832.0, 1190.2), (826.0, 1194.6),
           (821.6, 1200.0), (818.6, 1206.0), (816.6, 1211.5), (815.6, 1216.0)]


def thigh_band_left(C):
    """her left inner thigh at the crotch: the leg-opening band's lower edge as one smooth curve to the contour."""
    g = L(C)
    ink = dil(g < 110, 1)
    H, W = g.shape
    xx = np.arange(W)[None, :].repeat(H, 0)
    okx = xx >= 815
    pts = [(x + 0.5, y + 0.5) for x, y in BAND_LO]
    R, G_, B = C[..., 0], C[..., 1], C[..., 2]
    cream = (R > 190) & (G_ > 150) & (B > 115) & ~ink
    tan = (R > 150) & (R < 190) & (G_ < 122) & ~ink
    out, SD = reedge(C, pts, (805, 1160, 885, 1225), r=7.0, soft=0.7, src_w=6, protect=ink | ~okx,
                     validA=cream & okx, validB=tan & okx, ramp_t=0.06)
    # the blue tick and dark dot on the contour's edge pixel column
    out[1204, 815] = 0.5 * (out[1202, 815] + out[1206, 815])
    out[1204, 816] = 0.5 * (out[1202, 816] + out[1206, 816])
    out[1203, 815] = 0.5 * (out[1202, 815] + out[1205, 815]) if g[1203, 815] > g[1202, 815] + 20 else out[1203, 815]
    return out


BAND_LO_R = [(996.5, 1161.5), (1004.5, 1159.1), (1012.5, 1157.1), (1020.5, 1155.3), (1028.5, 1153.9), (1036.5, 1152.9)]
RIM_IN_R = [(1027.6, 1110.5), (1028.0, 1116.5), (1029.0, 1122.5), (1030.2, 1128.5), (1031.4, 1133.5), (1032.8, 1139.5),
            (1034.0, 1145.5), (1035.0, 1151.5), (1035.9, 1157.5), (1036.6, 1163.5), (1037.4, 1169.5)]


def shorts_corner(C):
    """her left outer thigh under the shorts' corner: smooth band lower edge (no jog at the cuff flap end) and a
    clean rim boundary (no orange stair line on the pale band)."""
    g = L(C); ink = dil(g < 110, 1)
    R, G_, B = C[..., 0], C[..., 1], C[..., 2]
    band = (R > 205) & (G_ > 172) & (B < G_ - 15) & ~ink
    tan = (R > 170) & (G_ < 168) & (G_ > 110) & (B < G_ - 10) & ~ink
    rim = (B > R + 5) & (g > 150) & ~ink
    H, W = g.shape
    xx = np.arange(W)[None, :].repeat(H, 0); yy = np.arange(H)[:, None].repeat(W, 1)
    rimx = np.interp(yy, [p[1] for p in RIM_IN_R], [p[0] for p in RIM_IN_R])
    left_of_rim = xx + 0.5 < rimx - 0.6
    out, _ = reedge(C, BAND_LO_R, (985, 1140, 1040, 1175), r=4.0, soft=0.7, src_w=6, protect=ink | ~left_of_rim,
                    validA=tan & left_of_rim, validB=band & left_of_rim, ramp_t=0.12)
    g2 = L(out); ink2 = dil(g2 < 110, 1)
    R, G_, B = out[..., 0], out[..., 1], out[..., 2]
    skin = (R > 170) & (B < G_ - 10) & ~ink2
    rim = (B > R + 5) & (g2 > 140) & ~ink2
    out, _ = reedge(out, RIM_IN_R, (1015, 1105, 1050, 1175), r=2.5, soft=0.6, src_w=4, protect=ink2,
                    validA=skin, validB=rim, ramp_t=0.05)
    return out


def shorts_corner2(C):
    """cuff top edge as one anti-aliased curve; hem/outline junction without light specks; rim inner light line."""
    g = L(C); ink = dil(g < 100, 1)
    xs = np.arange(904, 1019, 2, dtype=float)
    meas = []
    for x in xs.astype(int):
        col = g[1100:1150, x]
        for i in range(1, 50):
            if col[i] >= 165 and col[i - 1] < 165 and col[i - 1] > 60:
                meas.append((x, 1100 + i - 1 + 0.5 + (165 - col[i - 1]) / (col[i] - col[i - 1]))); break
    mx, my = np.array(meas).T
    p = np.polyfit(mx, my, 2); r = my - np.polyval(p, mx); k = np.abs(r) < 1.5; p = np.polyfit(mx[k], my[k], 2)
    pts = [(x + 0.5, np.polyval(p, x)) for x in np.arange(898, 1021, 6, dtype=float)]
    out, _ = reedge(C, pts, (890, 1100, 1025, 1150), r=2.2, soft=0.6, src_w=3, protect=ink, validA=~ink, validB=~ink,
                    ramp_t=0.04)
    # light specks inside the hem/outline junction: take the denim side colour
    for (x, y) in [(1032, 1106), (1033, 1106), (1034, 1107), (1037, 1108)]:
        nb = [out[yy, xx] for (xx, yy) in [(x - 1, y), (x + 1, y), (x, y - 1)] if g[yy, xx] < 140 and g[yy, xx] > 60]
        if nb: out[y, x] = np.mean(nb, 0)
    # the rim's light inner edge, as one smooth line
    cov = stroke_cov(g.shape, [(x + 1.0, y) for x, y in RIM_IN_R], lambda t: np.full_like(t, 1.1))
    yy = np.arange(g.shape[0])[:, None]
    cov *= np.clip((yy - 1111) / 4.0, 0, 1) * np.clip((1170 - yy) / 6.0, 0, 1)
    out = paint(out, cov, (204, 228, 240), 0.8)
    # remnant of the old jog in the band edge
    for y in (1151, 1152):
        for x in range(1017, 1025):
            ref = 0.5 * (out[y, x - 3] + out[y, x + 3])
            if out[y, x, 1] < ref[1] - 4: out[y, x] = ref
    return out


def denim_specks(C, box=(596, 1036, 1000, 1132), k=15):
    """grey specks on the denim: small blobs clearly less blue than their neighbourhood, not darker (strokes are),
    away from ink lines."""
    x0, y0, x1, y1 = box
    sub = C[y0:y1, x0:x1]
    med = np.stack([cv2.medianBlur(np.clip(sub[..., c], 0, 255).astype(np.uint8), k).astype(np.float32)
                    for c in range(3)], -1)
    sat = sub[..., 2] - sub[..., 0]; msat = med[..., 2] - med[..., 0]
    g = sub.mean(2); mg = med.mean(2)
    near_ink = dil(g < 75, 2)
    denim = (med[..., 2] > med[..., 0] + 25) & (mg > 70)
    m = (msat - sat > 6) & (g > mg - 12) & denim & ~near_ink
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool)
    keep[1:] = (st[1:, cv2.CC_STAT_AREA] <= 30) & (np.maximum(st[1:, cv2.CC_STAT_WIDTH], st[1:, cv2.CC_STAT_HEIGHT]) <= 10)
    m = keep[lab]
    yy, xx = np.mgrid[y0:y1, x0:x1]
    m &= ~((xx >= 746) & (xx < 798) & (yy < 1078))          # the button
    M = np.zeros(C.shape[:2], bool); M[y0:y1, x0:x1] = m
    V = np.zeros(C.shape[:2], bool); V[y0:y1, x0:x1] = denim & ~near_ink & ~dil(m, 1)
    out = erase(C, M, grow=1, valid=V, feather=0.6)
    # faint 1-row light line on the denim (old patch edge)
    for x in range(604, 642):
        ref = 0.5 * (out[1079, x] + out[1081, x])
        if out[1080, x].mean() > ref.mean() + 2: out[1080, x] = ref
    return out, M


if __name__ == '__main__':
    C = load(F + '/work/c_s5.png')
    C = waist_left(C)
    C = vline_right(C)
    C = nub(C)
    C = spire(C)
    C = thigh_band_left(C)
    C = shorts_corner(C)
    C = shorts_corner2(C)
    C, _ = denim_specks(C)
    C, _ = denim_specks(C)
    save(C, F + '/work/c_s6.png')
