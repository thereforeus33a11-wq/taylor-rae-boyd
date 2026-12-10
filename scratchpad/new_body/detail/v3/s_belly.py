"""Stage 4: abdomen depth (soft, toned, never a six-pack), painted in code on top of A."""
import numpy as np, cv2
from common import *
from paint import *
SH = hexc('#e7ae9c')      # main shade, a step deeper than ref1's #ecbfae so it reads at full figure
DEEP = hexc('#dc9888')
HIP_OP = 0.30

def _a2_stroke(pts, wmax, segs):
    # cand_A's own (A2) iliac dash stroke, reproduced exactly so its ghost can be divided back out
    m = np.zeros((H * 2, W * 2), np.uint8); n = len(pts)
    for i in range(n - 1):
        t = i / (n - 1)
        sg = [(a0, a1) for a0, a1 in segs if a0 <= t <= a1]
        if not sg: continue
        a0, a1 = sg[0]; tt = (t - a0) / (a1 - a0)
        w = wmax * np.sin(np.pi * tt) ** 1.2
        if w < 0.3: continue
        a, b = (pts[i] * 2).astype(int), (pts[i + 1] * 2).astype(int)
        cv2.line(m, tuple(a), tuple(b), 255, max(1, int(round(w * 2))), cv2.LINE_AA)
    return cv2.resize(m.astype(np.float32) / 255.0, (W, H), interpolation=cv2.INTER_AREA)

def clear_A_dashes(OUT, log):
    # fix1: invert cand_A's 'over #8a4a44 at 0.18' iliac dashes (3 short pieces a side) so no ghost sits beside the new crease
    col = hexc('#8a4a44'); tot = np.zeros((H, W), np.float32)
    for side in (-1, 1):
        p0 = (946 + side * 150, 1102); p1 = (946 + side * 141, 1144); p2 = (946 + side * 114, 1172)
        ln_pts = bez((p0[0] - side * 2, p0[1]), (p1[0] - side * 2.5, p1[1]), (p2[0] - side * 2, p2[1]), n=80)
        a = gblur(_a2_stroke(ln_pts, 1.3, ((0.08, 0.26), (0.36, 0.55), (0.64, 0.76))), 0.7) * 0.18
        a *= (BELLY & (skin_now(OUT) > 0) & ~tattoo)
        tot = np.maximum(tot, a)
    OUT = (OUT - tot[..., None] * col) / (1 - tot[..., None])
    log['A_dash_px'] = int((tot > 0.01).sum())
    return OUT
CREAM = hexc('#fbe8dc')

def soft_region(poly, feather):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.round(np.asarray(poly)).astype(np.int32)], 255)
    return gblur(m / 255.0, feather)

def belly_stage(OUT, log, k=1.0):
    OUT = clear_A_dashes(OUT.copy(), log)
    skb = (BELLY & ~metal).astype(np.float32) * skin_now(OUT)
    skb = gblur(skb, 0.6) * skb
    tee = objects & box(690, 1000, 1230, 1075)
    dhem = cv2.distanceTransform((~tee).astype(np.uint8), cv2.DIST_L2, 5)
    xs = XX.astype(np.float32)
    # 1. shade band under the tee hem: deeper at the flanks, a slightly irregular soft lower edge
    hh = 8.0 + 5.0 * np.clip(np.abs(xs - 946) / 230.0, 0, 1) ** 1.5 + 1.0 * np.sin(xs / 23.0)
    band = np.clip((hh - dhem) / 3.0, 0, 1) * (YY < 1092)
    OUT = mult(OUT, gblur(band, 1.8) * skb * 0.44 * k, SH)
    # 2. oblique / flank planes turning away (soft cel: defined shape, soft edge). Image-left is the lit side.
    xl = lambda y: np.interp(y, [1040, 1080, 1110, 1150, 1185], [800, 796, 792, 797, 806])
    xr = lambda y: np.interp(y, [1040, 1080, 1110, 1150, 1185], [1094, 1098, 1102, 1097, 1088])
    ys = np.arange(1030, 1195)
    polyL = [(690, 1030)] + [(xl(y), y) for y in ys] + [(690, 1195)]
    polyR = [(1230, 1030)] + [(xr(y), y) for y in ys] + [(1230, 1195)]
    fl = soft_region(polyL, 5.0); fr = soft_region(polyR, 5.0)
    # deeper toward the contour (form turning), but kept off the grey outline by skb
    dsideL = np.clip((xl(YY) - xs) / 80.0, 0, 1) ** 1.2; dsideR = np.clip((xs - xr(YY)) / 80.0, 0, 1) ** 1.2
    OUT = mult(OUT, fl * (0.15 + 0.32 * dsideL) * skb * k, SH)
    OUT = mult(OUT, fr * (0.20 + 0.36 * dsideR) * skb * k, SH)
    # highlight ridge along the inner edge of each oblique plane (soft, narrow)
    ridgeL = soft_region([(xl(y) + 1, y) for y in ys] + [(xl(y) + 9, y) for y in ys[::-1]], 2.5)
    ridgeR = soft_region([(xr(y) - 9, y) for y in ys] + [(xr(y) - 1, y) for y in ys[::-1]], 2.5)
    OUT = over(OUT, (ridgeL * 0.20 + ridgeR * 0.12) * skb * (YY > 1066) * k, CREAM)
    # 3. lower belly: soft, rounded, rolling into the hips; shade outside a lit oval, under the navel
    yy, xx = YY.astype(np.float32), xs
    e = np.sqrt(((xx - 946) / 150.0) ** 2 + ((yy - 1128) / 50.0) ** 2)
    outside = np.clip((e - 0.92) / 0.35, 0, 1) * np.clip((yy - 1088) / 30.0, 0, 1)
    OUT = mult(OUT, gblur(outside, 3.0) * skb * 0.36 * k, SH)
    # fold above the belt at the centre (the lower-belly roll)
    belt = objects & box(690, 1130, 1230, 1200)
    dbelt = cv2.distanceTransform((~belt).astype(np.uint8), cv2.DIST_L2, 5)
    fold = np.clip((6.5 - dbelt) / 3.0, 0, 1) * (np.abs(xx - 946) < 120) * np.clip(1 - np.abs(xx - 946) / 120.0, 0, 1) ** 0.5
    OUT = mult(OUT, gblur(fold, 1.0) * skb * 0.32 * k, SH)
    # 4. hip creases (iliac / V): soft shadow on the outer side, a broken warm line, a narrow highlight inside;
    #    they run down toward the belt and under the hip tattoos (tattoo pixels are restored on top at the end)
    for side in (-1, 1):
        p0 = (946 + side * 146, 1086); p1 = (946 + side * 134, 1140); p2 = (946 + side * 98, 1180)
        pts = bez(p0, p1, p2)
        shade = gblur(stroke(bez((p0[0] + side * 7, p0[1]), (p1[0] + side * 8, p1[1]), (p2[0] + side * 8, p2[1] + 2)), 11.0, taper=0.7), 3.0)
        OUT = mult(OUT, shade * skb * 0.58 * k, DEEP)
        ridge = gblur(stroke(bez((p0[0] - side * 5, p0[1] + 4), (p1[0] - side * 6, p1[1]), (p2[0] - side * 5, p2[1] - 2)), 4.0, taper=0.8), 2.0)
        OUT = over(OUT, ridge * skb * 0.22 * k, CREAM)
        # fix1: upper segment dropped (the V shadow carries the form); lower one red-brown multiply, softer, ~30% less contrast
        ln = gblur(stroke(pts, 1.6, segs=((0.52, 0.90),), taper=1.4), 0.7)
        OUT = mult(OUT, ln * skb * HIP_OP * k, hexc('#b8705f'))
    # 5. centre line (linea alba) from under the hem to the navel: a narrow soft groove, lit edge on the image-left.
    #    His barbell ball sits on it, so the groove is also carried by the two upper-ab planes beside it.
    groove = soft_region([(942.5, 1058), (949.5, 1058), (948.5, 1090), (943.5, 1090)], 1.6)
    groove *= np.clip((yy - 1056) / 6.0, 0, 1) * np.clip((1094 - yy) / 6.0, 0, 1)
    OUT = mult(OUT, groove * skb * 0.55 * k, DEEP)
    gwide = soft_region([(931, 1058), (962, 1058), (956, 1094), (936, 1094)], 4.0) * np.clip((1098 - yy) / 8.0, 0, 1)
    OUT = mult(OUT, gwide * skb * 0.30 * k, SH)
    glit = soft_region([(936.0, 1062), (939.5, 1062), (940.5, 1088), (937.5, 1088)], 1.2)
    OUT = over(OUT, glit * skb * 0.16 * k, CREAM)
    for cx in (906, 988):       # two very low-contrast upper-ab planes (highlight shapes, no horizontal lines)
        pl = disc(cx, 1078, 30, 13, 0.8, 0)
        OUT = over(OUT, pl * skb * 0.10 * k, CREAM)
    # 6. navel a touch deeper (metal untouched): warm halo
    OUT = mult(OUT, disc(946, 1097, 17, 24, 0.7) * skb * 0.18 * k, DEEP)
    return OUT

def restore_tattoos(OUT, BASE):
    """tattoo ink stays BASE's pixels; the skin around and under the ink edges takes the new shading in proportion
    to how much skin each edge pixel holds (no light halo around the tattoo)."""
    zone = tattoo
    Lb = tolab(BASE)[..., 0]
    skinpx = (~zone) & (BELLY | (cv2.dilate(BELLY.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0)) & (Lb > 70)
    ratio = np.where(skinpx[..., None], (OUT + 1) / (BASE + 1), 0)
    num = np.stack([gblur(ratio[..., c], 3.0) for c in range(3)], -1); den = gblur(skinpx.astype(np.float32), 3.0)[..., None]
    rs = np.where(den > 1e-3, num / np.maximum(den, 1e-4), 1.0)
    inka = np.clip((80.0 - Lb) / (80.0 - 50.0), 0, 1)
    res = BASE * (1 + (rs - 1) * (1 - inka[..., None]))
    OUT = OUT.copy(); OUT[zone] = res[zone]
    return OUT

def restore_metal(OUT, BASE):
    """navel metal stays BASE's pixels; its anti-aliased edge pixels take the new skin shading in proportion
    to their skin fraction (so no pale ring appears around the ball or ring)."""
    zone = metal & box(900, 1050, 1000, 1160)
    Bi = BASE.astype(np.float32)
    skinpx = (~metal) & BELLY & (skin_now(BASE) > 0)
    ratio = np.where(skinpx[..., None], (OUT + 1) / (BASE + 1), 0)
    num = np.stack([gblur(ratio[..., c], 2.0) for c in range(3)], -1); den = gblur(skinpx.astype(np.float32), 2.0)[..., None]
    rs = np.where(den > 1e-3, num / np.maximum(den, 1e-4), 1.0)
    rb = Bi[..., 0] - Bi[..., 2]
    frac = np.clip((rb - 12.0) / 22.0, 0, 1) * np.clip((Bi.mean(2) - 120) / 60.0, 0, 1)
    res = Bi * (1 + (rs - 1) * frac[..., None])
    OUT = OUT.copy(); OUT[zone] = res[zone]
    return OUT

def tick_fix(OUT, BASE, T5):
    """fix2: row y 1149, x 761-764 on the image-left hip tattoo edge: cand_A had painted skin over T5's tattoo-edge
    pixels there. Put T5's pixels back and give them the new hip shade only by skin fraction (as restore_tattoos)."""
    zone = tattoo
    Lb = tolab(BASE)[..., 0]
    skinpx = (~zone) & (BELLY | (cv2.dilate(BELLY.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0)) & (Lb > 70)
    ratio = np.where(skinpx[..., None], (OUT + 1) / (BASE + 1), 0)
    num = np.stack([gblur(ratio[..., c], 3.0) for c in range(3)], -1); den = gblur(skinpx.astype(np.float32), 3.0)[..., None]
    rs = np.where(den > 1e-3, num / np.maximum(den, 1e-4), 1.0)
    Lt = tolab(T5)[..., 0]
    inka = np.clip((80.0 - Lt) / (80.0 - 50.0), 0, 1)
    res = T5 * (1 + (rs - 1) * (1 - inka[..., None]))
    OUT = OUT.copy()
    m = box(763, 1149, 765, 1150)            # cand_A's skin over T5 tattoo pixels -> T5 tattoo edge, shaded by skin fraction
    OUT[m] = res[m]
    # x 761-762: rows 1148 and 1150 hold skin there, so this row takes their mean (a straight edge, no mauve notch)
    OUT[1149, 761:763] = 0.5 * (OUT[1148, 761:763] + OUT[1150, 761:763])
    return OUT
