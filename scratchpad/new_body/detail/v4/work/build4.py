#!/usr/bin/env python3
"""Round 4: T7_E1/T7_E2 -> T8_E1/T8_E2. Code only (numpy/OpenCV/PIL), no image model.
Fixes 1-6 and 8 are identical on both; fix 7 (lash flick) is E2 only."""
import sys, os, json, struct, warnings
warnings.filterwarnings('ignore')
sys.dont_write_bytecode = True                      # nothing is written into v3
V3 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v3'
V4 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v4'
sys.path.insert(0, V3)
from common import *                                # T (T5), masks, helpers (read only)
from paint import bez, stroke, disc, over, mult
import cv2
from scipy import ndimage as ndi

P = dict(F5_OP=1.5, F5_SAT=0.8, F5_NORM=0.55,
         FL_ELB=0.17, FL_CRK=0.10, FL_KNU=0.17, FL_TIP=0.24,
         TICK_OP=0.22, NECK_OP=0.15, FLANK_C=0.15)
LOG = {}
T5 = T.copy()
EYE_EYE = box(962, 306, 1066, 366) | box(864, 318, 938, 366)   # eye builder boxes (inclusive ends)
TICK_BOX = box(574, 930, 604, 975) | box(1316, 945, 1344, 995)

def lab(X): return tolab(X)
def unlab(L): return fromlab(L)

# ------------------------------------------------------------------ fix 5 prep: the face freckle layer of round 3
src = open(os.path.join(V3, 's_face.py')).read().replace('return OUT, fa, info', 'return OUT, fa, info, fc')
def freckle_layer(X):
    ns = {'__name__': 's_face_v4', '__file__': os.path.join(V3, 's_face.py')}   # fresh module = fresh seeded rng
    exec(compile(src, 's_face.py', 'exec'), ns)
    _, fa, info, fc = ns['face_stage'](X.copy())
    return fa, fc, info

# ------------------------------------------------------------------ fix 1: contour ink back to T5
def fix1(O, cur_is_changed):
    L5 = lab(T5)[..., 0]
    body = BODY | HAND_L | HAND_R
    R_ = (cv2.dilate(body.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0) & (YY >= 500) & ~EYES & ~TICK_BOX \
        & ~tattoo & ~metal & ~box(830, 230, 1100, 500)
    K = R_ & (L5 < 60)
    d = cv2.distanceTransform((~K).astype(np.uint8), cv2.DIST_L2, 5)
    band = R_ & (d <= 2.5)
    si = (R_ & (L5 > 68) & (d >= 3)).astype(np.float32)
    def est(s):
        den = gblur(si, s); nrm = np.maximum(den, 1e-5)[..., None]
        return (np.stack([gblur(T5[..., c] * si, s) for c in range(3)], -1) / nrm,
                np.stack([gblur(O[..., c] * si, s) for c in range(3)], -1) / nrm, den)
    S5a, S7a, da = est(3.0); S5b, S7b, db = est(9.0)
    wa = np.clip(da / 0.05, 0, 1)[..., None]; wb = np.clip(db / 0.01, 0, 1)[..., None]
    S5 = wa * S5a + (1 - wa) * S5b; S7 = wa * S7a + (1 - wa) * S7b
    diff = (S7 - S5) * np.maximum(wa, wb)            # no skin estimate at all -> T5 exactly
    g5 = T5.mean(2); gs = np.where(wb[..., 0] > 0, S5.mean(2), 200.0)
    a = np.clip((gs - g5) / np.maximum(gs - 35, 20), 0, 1)
    tgt = T5 + (1 - a)[..., None] * diff
    w = np.where(d < 0.5, 1.0, np.where(d <= 1.5, 0.75, 0.35)) * band * cur_is_changed
    out = O + w[..., None] * (tgt - O)
    LOG['fix1_px'] = int(((np.abs(out - O).max(2)) > 0.5).sum())
    LOG['fix1_core_px'] = int((K & (w > 0) & (np.abs(out - O).max(2) > 0.5)).sum())
    return out

# ------------------------------------------------------------------ fix 2: elbow crook creases
CREASE = hexc('#b8705f'); INKW = hexc('#502726')
def fix2(O):
    O = O.copy(); tot = np.zeros((H, W), np.float32)
    for (p, comp, sg) in ((((582, 939), (584, 952), (592, 966)), ARM_L, (0.06, 0.92)),
                          (((1327, 951), (1329.5, 968), (1330, 989)), ARM_R, (0.24, 0.80))):
        ok = gblur(comp.astype(np.float32), 0.6) * comp * (skin_now(O) > 0)
        a_old = gblur(stroke(bez(*p), 1.8, segs=(sg,), taper=1.8), 0.6) * ok * 0.36
        O = O / (1 - a_old[..., None] * (1 - CREASE / 255.0))          # divide the old multiply back out
        a_new = gblur(stroke(bez(*p), 1.5, segs=(sg,), taper=2.8), 0.85) * ok * P['TICK_OP']
        O = over(O, a_new, INKW)
        tot = np.maximum(tot, np.maximum(a_old, a_new))
    LOG['fix2_px'] = int((tot > 0.004).sum())
    return O

# ------------------------------------------------------------------ fix 3: neck tendon strokes
def fix3(O):
    O = O.copy()
    nk = NECK & (YY >= 526) & (YY <= 584) & skin.astype(bool)
    ok = gblur(nk.astype(np.float32), 0.7) * nk
    tot = np.zeros((H, W), np.float32)
    BROWN = hexc('#c99a86')
    for (p0, p1, p2, segs) in (((903, 530), (913, 557), (940, 575), ((0.05, 0.55), (0.62, 0.96))),
                               ((999, 532), (987, 558), (959, 575), ((0.04, 0.5), (0.58, 0.95)))):
        a_old = gblur(stroke(bez(p0, p1, p2), 1.6, segs=segs, taper=1.3), 0.5) * ok * 0.30
        O = O / (1 - a_old[..., None] * (1 - CREASE / 255.0))
        # a soft brown shade along the same path: wider, blurred, lower opacity, ends fade out
        a_new = gblur(stroke(bez(p0, p1, p2), 2.6, segs=segs, taper=1.8), 1.3) * ok * P['NECK_OP']
        O = mult(O, a_new, BROWN)
        tot = np.maximum(tot, np.maximum(a_old, a_new))
    LOG['fix3_px'] = int((tot > 0.004).sum())
    return O

# ------------------------------------------------------------------ fix 4: greenish smudge on the image-left cheek
def fix4(B):
    reg = box(880, 358, 916, 388) & ~EYE_EYE
    lb = lab(B)
    sk = reg & (skin_now(B) > 0) & (lb[..., 0] > 62)
    ring = box(872, 356, 924, 398) & ~box(886, 362, 910, 382) & (skin_now(B) > 0) & (lb[..., 0] > 62) & ~EYE_EYE
    a_ref = np.median(lb[..., 1][ring]); b_ref = np.median(lb[..., 2][ring])
    w = np.clip((a_ref - lb[..., 1] - 1.0) / 5.0, 0, 1) * sk
    w = np.maximum(w, np.clip((b_ref - lb[..., 2] - 1.5) / 5.0, 0, 1) * sk * (lb[..., 1] < a_ref))
    w = gblur(w.astype(np.float32), 1.0) * sk
    lb2 = lb.copy()
    lb2[..., 1] += w * (a_ref - lb[..., 1]); lb2[..., 2] += w * (b_ref - lb[..., 2])
    out = np.where(sk[..., None], unlab(lb2), B)
    out = B + (out - B) * (w > 0.01)[..., None]
    LOG['fix4_px'] = int((np.abs(out - B).max(2) > 0.5).sum()); LOG['fix4_ref_ab'] = [round(float(a_ref), 1), round(float(b_ref), 1)]
    return out

# ------------------------------------------------------------------ fix 5: face freckles bolder (same shapes / places)
BASEF = hexc('#f9e1d5'); TL = hexc('#de877d'); TD = hexc('#bd6763')
def fix5(O, fa, fc):
    k = fa[..., None]
    Bse = (O - 0.3 * k * fc) / np.maximum(1 - k + 0.7 * k * fc / BASEF, 1e-3)
    Bse = np.where((fa > 0.001)[..., None], Bse, O)
    Bse = fix4(Bse)
    lt = np.clip((fc.mean(2) - 120) / 70.0, 0, 1)[..., None]           # lighter dot colour -> #de877d, darker -> #bd6763
    tgt = lt * TL + (1 - lt) * TD
    fc2 = fc + P['F5_SAT'] * (tgt - fc)
    fa2 = np.clip(1 - (1 - fa) ** P['F5_OP'], 0, 0.86)[..., None]     # +10-15 opacity points at typical dot alpha
    nm = P['F5_NORM']
    out = Bse * (1 - fa2) + ((1 - nm) * (Bse * fc2 / BASEF) + nm * fc2) * fa2
    LOG['fix5_px'] = int((fa > 0.004).sum())
    return out

# ------------------------------------------------------------------ fix 6: flush on elbows, crooks, knuckles, fingertips
FL = hexc('#f08a80')
def fix6(O):
    f = np.zeros((H, W), np.float32)
    def addf(m, op):
        nonlocal f; f = np.maximum(f, m * op)
    addf(disc(566, 928, 20, 28, 0.6, 35), P['FL_ELB']); addf(disc(1366, 930, 20, 28, 0.6, -35), P['FL_ELB'])
    addf(disc(600, 950, 13, 11, 0.6), P['FL_CRK']); addf(disc(1324, 958, 13, 11, 0.6), P['FL_CRK'])
    for (x, y) in [(210, 1306), (252, 1304), (292, 1322), (323, 1339), (1612, 1306), (1652, 1310), (1692, 1320), (1722, 1333)]:
        addf(disc(x, y, 7, 6, 0.8), P['FL_KNU'])
    for (x, y) in [(163, 1396), (218, 1425), (272, 1420), (318, 1394), (1772, 1354), (1740, 1386), (1682, 1399), (1612, 1390)]:
        addf(disc(x, y, 6, 6, 0.8), P['FL_TIP'])
    L = lab(O)[..., 0]
    sk = skin_now(O) * (ARM_L | ARM_R | HAND_L | HAND_R) * (L > 55)
    f = f * gblur(sk, 0.8) * sk
    LOG['fix6_px'] = int((f > 0.004).sum())
    return over(O, f, FL)

# ------------------------------------------------------------------ fix 8: flank shade toward warm peach
def fix8(O):
    xl = lambda y: np.interp(y, [1040, 1080, 1110, 1150, 1185], [800, 796, 792, 797, 806])
    xr = lambda y: np.interp(y, [1040, 1080, 1110, 1150, 1185], [1094, 1098, 1102, 1097, 1088])
    xs = XX.astype(np.float32)
    side = np.clip((xl(YY) - xs + 10) / 40.0, 0, 1) + np.clip((xs - xr(YY) + 10) / 40.0, 0, 1)
    lb = lab(O); l5 = lab(T5)
    shade = np.clip((l5[..., 0] - lb[..., 0] - 2.0) / 8.0, 0, 1)
    skb = (BELLY & ~metal & ~tattoo).astype(np.float32) * skin_now(O)
    w = gblur(np.clip(side, 0, 1) * shade * skb, 1.0) * skb * (YY >= 1040) * (YY <= 1195)
    # peach: lower chroma a little, nudge hue toward #dc9888's 38.5 deg is already ~equal, so chroma + slight lift
    s = 1 - P['FLANK_C'] * w
    lb2 = lb.copy(); lb2[..., 1] *= s; lb2[..., 2] *= s; lb2[..., 0] += 1.2 * w
    out = O + w[..., None] * 0 + (unlab(lb2) - O) * (w > 0.005)[..., None]
    LOG['fix8_px'] = int((np.abs(out - O).max(2) > 0.5).sum())
    return out

# ------------------------------------------------------------------ fix 7: E2 lash flick
def fix7(O):
    O = O.copy()
    g = O @ np.array([0.299, 0.587, 0.114], np.float32)
    ink = (O[337, 884] + O[338, 886] + O[338, 888]) / 3
    # 1. rebuild: rows 333-335 above the lid between x 884-888 take the lid-skin interpolated across the flick
    for y in (333, 334, 335):
        xa, xb = 883, 889
        if y == 335: xa, xb = 882, 890
        for x in range(xa + 1, xb):
            t = (x - xa) / (xb - xa)
            O[y, x] = (1 - t) * O[y, xa] + t * O[y, xb]
    # row 335 left part is the lid edge rising to the left: keep x<=883 as is; clean lid top rows 336-337
    for x in range(883, 892):
        for y in (336, 337):
            if g[y, x] > 15 and y == 337: O[y, x] = ink if x < 889 else O[y, x]
    # 2. lid top edge as one clean AA line from (882.5,335.3) to (892,337.0)
    SS = 8; x0, y0, x1, y1 = 878, 328, 896, 342
    m = np.zeros(((y1 - y0) * SS, (x1 - x0) * SS), np.uint8)
    poly = np.array([[882.0, 335.2], [892.5, 336.9], [892.5, 340], [882.0, 340]]) - [x0, y0]
    cv2.fillPoly(m, [np.round(poly * SS).astype(np.int32)], 255, cv2.LINE_AA)
    # 3. a clean thin flick: from the lid top at (888.6,336.4) up-left to (885.6,333.1), tapering
    pts = np.array([[888.8, 336.6], [887.6, 335.0], [886.5, 333.9], [885.7, 333.2]])
    for i in range(len(pts) - 1):
        wv = 1.05 * (1 - i / (len(pts) - 1)) + 0.35
        p = (pts[i] - [x0, y0]) * SS; q = (pts[i + 1] - [x0, y0]) * SS
        cv2.line(m, tuple(np.round(p).astype(int)), tuple(np.round(q).astype(int)), 255, max(1, int(round(wv * SS))), cv2.LINE_AA)
    a = cv2.resize(m.astype(np.float32) / 255.0, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    a[:, :4] = 0                                       # never touch the hair strand at x<882
    sub = O[y0:y1, x0:x1]
    sel = np.zeros_like(a); sel[5:9, 6:15] = 1         # only rows 333-336, x 884-892 (the flick zone) take the new ink
    sel[8, 4:15] = 1
    a = a * sel
    O[y0:y1, x0:x1] = sub * (1 - a[..., None]) + ink * a[..., None]
    return O

def build(name):
    X = np.array(Image.open(os.path.join(V3, f'T7_{name}.png')).convert('RGB')).astype(np.float32)
    X0 = X.copy()
    changed = (np.abs(X - T5).max(2) > 0).astype(np.float32)
    fa, fc, info = freckle_layer(X)
    LOG['face_dots'] = len(info)
    O = fix5(X, fa, fc)          # includes fix 4 on the freckle-free base
    O = fix1(O, changed)
    O = fix2(O)
    O = fix3(O)
    O = fix6(O)
    O = fix8(O)
    if name == 'E2':
        O = fix7(O)
    # hard protections: eye pixels of each variant (except fix 7 on E2), objects, outline, background
    keep = EYE_EYE.copy(); oc = OBJ_CORE.copy()
    if name == 'E2':
        FB = box(882, 332, 893, 339); keep &= ~FB; oc &= ~FB          # fix 7 zone
    prot = keep | oc | outline | ((T5.max(2) < 30) & (changed == 0)) | (YY > 1470)
    O[prot] = X0[prot]
    O = np.clip(np.round(O), 0, 255).astype(np.uint8)
    p = os.path.join(V4, f'T8_{name}.png')
    Image.fromarray(O, 'RGB').save(p, optimize=True)
    return O, X0

OBJ_CORE = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)) > 0   # clothes/hair/metal-dark, undilated
if __name__ == '__main__':
    res = {}
    for nm in sys.argv[1:] or ['E1', 'E2']:
        LOG.clear()
        O, X0 = build(nm)
        ch = np.abs(O.astype(int) - X0.astype(int)).max(2) > 0
        LOG['changed_vs_T7'] = int(ch.sum())
        res[nm] = dict(LOG)
        print(nm, LOG)
    json.dump(res, open(os.path.join(V4, 'work', 'build4_log.json'), 'w'), indent=1)
