"""bare hands = clothed hands with the gloves taken off, re-inked as clean vector-smooth lines.
Ink: the clothed outline and fingers (crisp; same geometry as the bare hand), inside the glove footprint the bare's own
black lines (finger lines up to the palm, the webs), in the cuff zone the bare wrist (the cuff was wider than the
wrist). All ink goes through revec (contour-smoothed fills -> crisp anti-aliased ink, no specks/glitter).
Fills: background grey; skin = pale palm layer (from the bare's palm pixels) inside the footprint, the clothed
(palm-side, already paler) finger colours outside, the forearm tan above the cuff's top edge (one crisp step).
The bare's brown palm creases are carried over multiplicatively."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from handmask import hand_masks
from revec import revec
F = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front'


def project(c, A, Bc):
    d = Bc - A
    a = np.clip(((Bc - c) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-3), 0, 1)
    res = np.linalg.norm(c - (A * a[..., None] + Bc * (1 - a[..., None])), axis=-1)
    return a, res


def poly_mask(shape, poly):
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.array(poly, np.int32)], 1)
    return m.astype(bool)


def bare_out(b):
    H, W = b.shape[:2]
    gb = L(b); R, G, B = b[..., 0], b[..., 1], b[..., 2]
    non = (gb >= 120) & (np.abs(R - B) < 16) & (np.abs(R - G) < 16)
    n, lab, st, _ = cv2.connectedComponentsWithStats(non.astype(np.uint8), connectivity=4)
    OUT = np.zeros((H, W), bool)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if (x == 0 or y == 0 or x + w >= W or y + h >= H) and a > 50: OUT |= lab == i
    return OUT


def hand(Bm, C, cfg, dbg=None):
    x0, y0, x1, y1 = cfg['box']
    b = Bm[y0:y1, x0:x1].copy(); c = C[y0:y1, x0:x1].copy()
    H, W = b.shape[:2]
    loc = lambda poly: poly_mask((H, W), [(x - x0, y - y0) for x, y in poly])
    M = hand_masks(c)
    OUT, GF, GFF, TI, SK, dout = M['OUT'], M['GF'], M['GFF'], M['TI'], M['SK'], M['dout']
    OUTb = bare_out(b); handB = ~OUTb
    CZ = loc(cfg['cuff'])
    KC = np.zeros((H, W), bool)
    for p in cfg.get('keepC', []): KC |= loc(p)
    k7 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    OUText = cv2.morphologyEx(OUT.astype(np.uint8), cv2.MORPH_OPEN, k7).astype(bool)
    dext = cv2.distanceTransform((~OUText).astype(np.uint8), cv2.DIST_L2, 5)
    gc = L(c); Lb = L(b)
    # ---- clothed ink alpha (best of ink-background / ink-skin / ink-fabric mixing)
    fab = GF & ~dil(TI, 1); Ff = nc_fill(c, ~fab, valid=fab)
    sk = SK & ~dil(TI, 1); Sf = nc_fill(c, ~sk, valid=sk)
    aF, rF = project(c, INK, Ff); aS, rS = project(c, INK, Sf); aB, rB = project(c, INK, BG)
    A_c = np.where((rB <= rS) & (rB <= rF), aB, np.where(rS <= rF, aS, aF))
    # ---- bare black-ink alpha (outlines, finger lines; not the brown creases)
    bh = cv2.morphologyEx(np.clip(Lb, 0, 255).astype(np.uint8), cv2.MORPH_BLACKHAT,
                          cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(np.float32)
    line = dil(bh > 12, 1) | (Lb < 110)
    Bloc = nc_fill(b, line | OUTb, valid=~line & ~OUTb)
    abS, rbS = project(b, INK, Bloc); abB, rbB = project(b, INK, BG)
    A_b = np.where(rbB < rbS, abB, abS) * dil(Lb < 40, 2)
    # ---- which source where
    FPd = dil(GFF, 4)
    SZ = np.zeros((H, W), bool)
    for p in cfg.get('stall', []): SZ |= loc(p)
    # the glove's own edge lines (fabric on one side, skin or a finger gap on the other) never become skin lines,
    # except the part that is the outer outline itself
    gapOUT = OUT & ~OUText
    gedge = (A_c >= 0.15) & dil(GF & ~TI, 2) & dil(SK | gapOUT, 2) & (dext > 4.5)
    useC = (~CZ & ~(dil(GF & ~TI, 3) & (dext > 6)) & ~SZ & ~gedge) | (KC & FPd)
    useB = ((dil(GFF, 1) & (dext > 9) & ~KC & ~SZ & ~dil(SK, 2)) | CZ)
    Bk = (A_b * useB) >= 0.5
    nB_, labB_, stB_, _ = cv2.connectedComponentsWithStats(Bk.astype(np.uint8), connectivity=8)
    smallB = np.isin(labB_, np.nonzero(stB_[:, 4] < 15)[0][1:]) & ~CZ
    A = np.maximum(A_c * useC, A_b * useB * ~dil(smallB, 1))
    # stall zone (finger bases under the glove): the finger lines as clean vector strokes measured on the clothed
    # lines (stall line above the glove edge, the two outlines of each finger gap below it)
    SA = np.zeros((H, W), np.float32)
    for pts, w, tp in cfg.get('strokes', []):
        q = [(x - x0, y - y0) for x, y in pts]
        SA = np.maximum(SA, stroke_cov((H, W), q, taper(w, tp, 0.0, 1.0, 0.9), ss=4, n=12))
    A = np.where(SZ, SA, A)
    for pts, w, ta, tb in cfg.get('xstrokes', []):
        q = [(x - x0, y - y0) for x, y in pts]
        A = np.maximum(A, stroke_cov((H, W), q, taper(w, ta, tb, 0.6, 0.9), ss=4, n=12))
    bgm = np.where(CZ, OUTb, OUT)
    # smooth re-drawn outline segments (near-vertical): ink = one stroke, fills split at the stroke's centre line
    for pts, w, side, half in cfg.get('relines', []):
        q = [(x - x0, y - y0) for x, y in pts]
        ys = np.arange(H) + 0.5
        cx = interp_ctrl(ys, [(y, x) for x, y in q])
        ylo, yhi = min(p_[1] for p_ in q), max(p_[1] for p_ in q)
        X = np.arange(W)[None, :] + 0.5
        rel = (X - cx[:, None]) * side
        rows = ((ys >= ylo) & (ys <= yhi))[:, None]
        band = rows & (np.abs(rel) < half)
        cov = stroke_cov((H, W), q, lambda t, w=w: np.full_like(t, w), ss=4, n=14)
        A = np.where(band, cov, A)
        bgm = np.where(band, rel < 0, bgm)
    for _ in range(3):                      # the background takes the outline's outer anti-aliasing (geodesic)
        bgm = dil(bgm, 1) & ((A < 0.5) | bgm)
    cls = (~bgm).astype(np.int32)
    # close outline breaks: where background meets skin with no ink in between, put ink
    lo = A < 0.5
    gap = (lo & dil(bgm & lo, 2) & dil(~bgm & lo, 2) & ~SZ & (dext < 4)) | (lo & dil(bgm & lo, 1) & dil(~bgm & lo, 1))
    A = np.where(gap, 1.0, A)
    ink, (cov_bg, cov_sk), info = revec(A, cls, sig=cfg.get('sig', 1.0), min_region=1.0, report=True)
    # ---- skin colour field
    gb_ok = (b[..., 1] / np.maximum(b[..., 0], 1) > 0.72) & (Lb > 165) & (bh < 5) & ~dil(bh > 10, 2) & (b[..., 2] < b[..., 1])
    doutb = cv2.distanceTransform(handB.astype(np.uint8), cv2.DIST_L2, 5)
    vp = (FPd | CZ) & gb_ok & (doutb > 8)
    F0 = nc_fill(b, ~vp, valid=vp)
    Wt = vp.astype(np.float32) + 0.05
    sigP = cfg.get('sigP', 4.0)
    P = cv2.GaussianBlur(F0 * Wt[..., None], (0, 0), sigP) / cv2.GaussianBlur(Wt, (0, 0), sigP)[..., None]
    fsk = SK & ~dil(TI, 1) & ~dil(GFF, 6) & ~CZ & (A_c < 0.05)
    Fsk = nc_fill(c, ~fsk, valid=fsk)
    # forearm tan above the cuff's top edge (clothed), crisp step
    Tc = CZ & ~OUT & (A_c < 0.5) & ~dil(GF, 1)
    n, lab = cv2.connectedComponents(Tc.astype(np.uint8), connectivity=4)
    top_lab = set(np.unique(lab[:3][Tc[:3]])) if Tc[:3].any() else set()
    cyx = [(yy, xx) for xx, yy in cfg['cuff']]
    ytop = min(y for y, x in cyx) - y0
    top_lab = set(np.unique(lab[max(ytop, 0):max(ytop, 0) + 3][Tc[max(ytop, 0):max(ytop, 0) + 3]])) - {0}
    T = np.isin(lab, list(top_lab))
    cols = np.nonzero(T.any(0))[0]
    cut = np.full(W, np.nan)
    for x in cols: cut[x] = np.nonzero(T[:, x])[0].max() + 1.0
    xs = np.arange(W)
    good = ~np.isnan(cut)
    cut = np.interp(xs, xs[good], cut[good])
    cut = smooth1d(cut, cfg.get('cut_sig', 2.0))
    yy = np.arange(H)[:, None] + 0.0
    tcov = np.clip(cut[None, :] - yy, 0, 1)                      # 1 above the cut (tan)
    tv = CZ & ~OUT & (A_c < 0.05) & ~dil(GF, 2) & (tcov > 0.99) & (gc > 100)
    Tf = nc_fill(c, ~tv, valid=tv)
    czf = cv2.GaussianBlur(CZ.astype(np.float32), (0, 0), 1.0)
    pz = np.clip(cv2.GaussianBlur(dil(GFF, 3).astype(np.float32), (0, 0), 0.7) + czf, 0, 1)
    pale_or_tan = P * (1 - tcov[..., None]) + Tf * tcov[..., None]
    Skin = pale_or_tan * pz[..., None] + Fsk * (1 - pz[..., None])
    # a rim band that the clothed shows on the forearm carries on a little past the tan line, fading (it follows the
    # silhouette, not the tan line)
    if cfg.get('rim_fade'):
        rimC = CZ & (tcov > 0.99) & (c[..., 2] > c[..., 1] + 8) & (c[..., 2] > c[..., 0]) & ~OUT & (A_c < 0.3)
        if rimC.sum() > 10:
            dsk = cv2.distanceTransform((ink < 0.5).astype(np.uint8), cv2.DIST_L2, 5)
            rw = np.median(dsk[rimC]) * 2.0
            rim_col = np.median(c[rimC], 0)
            band = (dsk > 0) & (dsk <= rw) & (cov_sk > 0.5) & CZ & dil(rimC, 14)
            fade = np.clip(1 - (yy - cut[None, :]) / float(cfg['rim_fade']), 0, 1) * (tcov < 0.99)
            wrim = cv2.GaussianBlur((band * fade).astype(np.float32), (0, 0), 0.6) * (cov_sk > 0.2)
            edge_soft = np.clip((rw + 0.5 - dsk) / 1.0, 0, 1)
            wrim = wrim * edge_soft
            Skin = Skin * (1 - wrim[..., None]) + rim_col * wrim[..., None]
    out = cov_bg[..., None] * BG + cov_sk[..., None] * Skin + ink[..., None] * INK
    # ---- the bare's brown palm creases (multiplicative), inside the footprint only
    crm = bh > 14
    nC_, labC_, stC_, _ = cv2.connectedComponentsWithStats(crm.astype(np.uint8), connectivity=8)
    big = np.isin(labC_, np.nonzero(stC_[:, 4] >= 18)[0][1:])
    cr = np.clip((bh - 10) / 25.0, 0, 1) * dil(big, 1) * (FPd & ~CZ & (dext > 9) & ~KC & ~SZ & ~dil(Lb < 40, 2) & handB & ~dil(OUTb, 4))
    cr = cv2.GaussianBlur(cr, (0, 0), 0.5)
    ratio = np.clip(b / np.maximum(Bloc, 1), 0.25, 1.0)
    out = out * (1 - cr[..., None] + cr[..., None] * ratio)
    # palm creases across the finger bases (the stall zone hides the bare's own), drawn as soft brown lines
    for pts, w in cfg.get('creases', []):
        q = [(x - x0, y - y0) for x, y in pts]
        cv_ = stroke_cov((H, W), q, taper(w, 0.25, 0.3, 0.5, 0.9), ss=4, n=12) * cov_sk
        out = paint(out, cv_, (118, 60, 44), 0.85)
    if dbg is not None:
        dbg.update(M=M, CZ=CZ, A=A, ink=ink, cls=cls, info=info, P=P, Skin=Skin, useB=useB, useC=useC, cut=cut)
    return out


HANDS = {
    'R': dict(box=(1100, 990, 1360, 1300),
              cuff=[(1100, 1030), (1240, 1030), (1240, 1092), (1170, 1122), (1100, 1122)],
              relines=[([(1135.6, 1072), (1138.9, 1079), (1141.6, 1088), (1143.8, 1097), (1145.2, 1106), (1145.6, 1114),
                         (1145.0, 1122), (1144.7, 1130), (1145.4, 1139), (1147.2, 1145), (1149.0, 1151), (1151.0, 1157)], 3.6, 1, 6.5)],
              keepC=[[(1172, 1124), (1186, 1124), (1200, 1140), (1240, 1151), (1266, 1156), (1266, 1168),
                      (1240, 1162), (1205, 1160), (1186, 1150), (1172, 1134)]],
              creases=[([(1187.0, 1187.4), (1200, 1189.6), (1215, 1190.0), (1230, 1189.8), (1243, 1188.4), (1251, 1184.0)], 2.0)],
              stall=[[(1203, 1186), (1250, 1182), (1262, 1190), (1270, 1200), (1276, 1203), (1279, 1214), (1206, 1214)],
                     [(1235, 1212), (1250, 1212), (1260, 1236), (1243, 1236)]],
              strokes=[([(1209.0, 1189.5), (1210.4, 1194), (1211.4, 1198), (1212.2, 1202)], 2.8, 0.3),
                       ([(1212.2, 1200.5), (1211.4, 1205), (1211.6, 1208), (1212.3, 1211), (1213.3, 1215), (1214.7, 1220)], 2.4, 0.0),
                       ([(1212.2, 1200.5), (1215.0, 1203.5), (1216.4, 1206.5), (1217.7, 1210), (1218.6, 1212.5), (1220.5, 1216), (1222.5, 1220)], 2.6, 0.0),
                       ([(1230.5, 1189), (1232.4, 1192), (1234.0, 1196), (1236.0, 1200), (1237.6, 1204), (1238.8, 1207.5)], 2.8, 0.3),
                       ([(1238.6, 1206.5), (1239.0, 1209), (1239.4, 1213), (1240.1, 1216), (1241.5, 1220), (1242.8, 1224), (1244.5, 1228), (1246.0, 1232), (1247.5, 1236), (1248.5, 1238)], 2.3, 0.0),
                       ([(1238.6, 1206.5), (1240.6, 1208.5), (1242.2, 1211), (1243.4, 1213), (1244.9, 1216), (1247.0, 1220), (1249.3, 1224), (1251.5, 1228), (1253.8, 1232), (1256.5, 1236), (1257.6, 1238)], 2.4, 0.0),
                       ([(1250.5, 1185), (1252.9, 1188), (1255.3, 1191), (1257.6, 1194), (1260.1, 1197), (1262.4, 1200), (1263.8, 1202.5)], 2.6, 0.3),
                       ([(1263.8, 1201.5), (1263.9, 1205), (1265.3, 1208), (1266.3, 1210), (1267.1, 1212), (1268.5, 1216), (1270.3, 1220)], 3.0, 0.0),
                       ([(1263.8, 1201.5), (1268.4, 1204), (1270.4, 1206), (1272.2, 1208), (1274.0, 1210), (1275.9, 1212), (1280.0, 1216), (1283.6, 1220)], 3.0, 0.0)]),
    'L': dict(box=(325, 990, 550, 1300),
              cuff=[(440, 1005), (545, 1005), (545, 1112), (505, 1112), (440, 1070)], rim_fade=14,
              stall=[[(410, 1174), (470, 1172), (468, 1190), (467, 1213), (421, 1213), (421, 1228), (404, 1228), (405, 1192)]],
              creases=[([(423.0, 1175.6), (432, 1177.2), (440, 1178.2), (450, 1178.6), (460, 1178.0), (468, 1176.2), (475, 1173.0)], 2.0)],
              xstrokes=[([(404.5, 1148.5), (410.0, 1146.2), (418.0, 1143.6), (426.0, 1141.6)], 2.6, 0.0, 0.6)],
              strokes=[([(427.0, 1175.5), (425.4, 1180), (423.7, 1184), (422.4, 1188), (420.6, 1192), (419.8, 1195)], 3.0, 0.25),
                       ([(420.3, 1193), (418.2, 1197), (416.4, 1200), (414.1, 1204), (412.4, 1208), (410.5, 1212), (408.4, 1216), (406.4, 1220), (404.2, 1224), (402.9, 1226), (402.0, 1228)], 2.6, 0.0),
                       ([(420.3, 1193), (419.0, 1198), (417.6, 1202), (416.4, 1208), (415.6, 1212), (414.8, 1216), (414.4, 1220), (413.6, 1224), (413.3, 1226), (413.0, 1229)], 2.4, 0.0),
                       ([(447.2, 1177), (445.3, 1183), (443.3, 1189), (441.3, 1195), (439.0, 1200), (437.0, 1205), (435.9, 1210), (434.7, 1216)], 2.6, 0.2),
                       ([(466.8, 1177), (465.0, 1181), (463.5, 1185), (462.2, 1189)], 3.0, 0.3),
                       ([(462.0, 1188), (460.2, 1191), (458.5, 1194), (457.4, 1197), (456.9, 1200), (455.4, 1204), (453.9, 1208), (452.4, 1212), (450.8, 1216)], 2.5, 0.0),
                       ([(462.0, 1188), (463.3, 1191), (463.4, 1194), (463.0, 1198), (462.5, 1202), (462.0, 1206), (461.4, 1210), (461.0, 1214), (460.6, 1216)], 2.3, 0.0)]),
}

if __name__ == '__main__':
    Bm = load(F + '/work/b_s3.png'); C = load(F + '/work/c_s10.png')
    res = Bm.copy()
    for k, cfg in HANDS.items():
        x0, y0, x1, y1 = cfg['box']
        D = {}
        o = hand(Bm, C, cfg, D)
        if D['info']: print(k, 'mixed regions:', D['info'])
        # feather into the original at the crop border
        H, W = o.shape[:2]
        wm = np.zeros((H, W), np.float32); wm[6:-6, 6:-6] = 1
        wm = cv2.GaussianBlur(wm, (0, 0), 2.0)
        res[y0:y1, x0:x1] = Bm[y0:y1, x0:x1] * (1 - wm[..., None]) + o * wm[..., None]
    save(res, F + '/work/b_t4.png')
