#!/usr/bin/env python3
"""measure_B.py IMG [--json OUT] : roll / turn / gaze of the front view, same measures as
the v3 measure step (iris-circle centres, eye corners, opening midpoints, bites, lobe hoops,
jaw-V mirror axis, lower-face offsets from that axis, iris place inside the opening).
Roll sign: + = image-right side higher."""
import sys, json, math, argparse
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

ap = argparse.ArgumentParser(); ap.add_argument('img'); ap.add_argument('--json')
args = ap.parse_args()
a = np.array(Image.open(args.img).convert('RGB')).astype(int)
R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = (R + G + B) / 3.0

def ang(p, q):
    return -math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))

def circfit(xs, ys):
    A = np.c_[2 * xs, 2 * ys, np.ones(len(xs))]; b = xs ** 2 + ys ** 2
    cx, cy, c = np.linalg.lstsq(A, b, rcond=None)[0]; return float(cx), float(cy), float(math.sqrt(c + cx * cx + cy * cy))

def comps(mask, x0, y0, minpx=4):
    lab, n = ndi.label(mask); out = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(xs) >= minpx:
            out.append(dict(n=int(len(xs)), cx=float(xs.mean() + x0), cy=float(ys.mean() + y0)))
    return sorted(out, key=lambda c: -c['n'])

res = {}
eyes = {'hisR': (725, 830, 340, 405), 'hisL': (850, 960, 330, 400)}
SC = 4
for nm, (x0, x1, y0, y1) in eyes.items():
    sub = cv2.resize(a[y0:y1, x0:x1].astype(np.float32), None, fx=SC, fy=SC, interpolation=cv2.INTER_CUBIC)
    r, g, b = [sub[..., i] for i in range(3)]; l = (r + g + b) / 3
    iris = (b > g + 18) & (r > g + 8) & (r < 170) & (b < 190)
    iris = ndi.binary_opening(iris, iterations=SC)
    lab, n = ndi.label(iris); big = np.argmax(np.bincount(lab.ravel())[1:]) + 1; iris = lab == big
    hull = cv2.convexHull(np.c_[np.nonzero(iris)[1], np.nonzero(iris)[0]].astype(np.int32))
    hm = np.zeros(iris.shape, np.uint8); cv2.fillPoly(hm, [hull], 1); hm = hm.astype(bool)
    ys, xs = np.nonzero(hm); top = ys.min()
    bd = hm & ~ndi.binary_erosion(hm); by, bx = np.nonzero(bd); k = by > top + 3 * SC
    cx, cy, rad = circfit(bx[k].astype(float), by[k].astype(float))
    scl = (np.minimum(np.minimum(r, g), b) > 120) & ((np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)) < 32)
    op = ndi.binary_closing(scl | hm, iterations=SC)
    lab, n = ndi.label(op); kk = lab[int(cy), int(cx)] if lab[int(cy), int(cx)] else np.argmax(np.bincount(lab.ravel())[1:]) + 1
    opm = lab == kk; oy, ox = np.nonzero(opm)
    li = np.argmin(ox); ri = np.argmax(ox)
    f = lambda v: (v + 0.5) / SC - 0.5
    res[nm] = dict(iris=(f(cx) + x0, f(cy) + y0, rad / SC),
                   cl=(f(float(ox[li])) + x0, f(float(oy[ox == ox[li]].mean())) + y0),
                   cr=(f(float(ox[ri])) + x0, f(float(oy[ox == ox[ri]].mean())) + y0), white=(0.0, 0.0))
eR, eL = res['hisR'], res['hisL']
roll = {}
roll['iris_centres'] = ang(eR['iris'][:2], eL['iris'][:2])
roll['outer_corners'] = ang(eR['cl'], eL['cr'])
roll['inner_corners'] = ang(eR['cr'], eL['cl'])
mR = ((eR['cl'][0] + eR['cr'][0]) / 2, (eR['cl'][1] + eR['cr'][1]) / 2)
mL = ((eL['cl'][0] + eL['cr'][0]) / 2, (eL['cl'][1] + eL['cr'][1]) / 2)
roll['opening_midpoints'] = ang(mR, mL)
# bites: dark round blobs below the lips
c = [d for d in comps(L[460:484, 812:878] < 70, 812, 460, 10) if d['n'] < 90][:2]
c = sorted(c, key=lambda d: d['cx'])
bites = [(d['cx'], d['cy']) for d in c]
if len(bites) == 2: roll['bites'] = ang(bites[0], bites[1])
# lobe hoops: dark pixels of the two lower hoops (boxes generous enough for both frames)
def hoop(box):
    x0, y0, x1, y1 = box
    m = (L[y0:y1, x0:x1] < 60) & (np.abs(R - B)[y0:y1, x0:x1] < 25)
    lab, n = ndi.label(m)
    if n == 0: return None
    big = np.argmax(np.bincount(lab.ravel())[1:]) + 1
    ys, xs = np.nonzero(lab == big); return (float(xs.mean() + x0), float(ys.mean() + y0))
hR = hoop((715, 425, 752, 470)); hL = hoop((952, 412, 985, 458))
if hR and hL: roll['lobe_hoops'] = ang(hR, hL)
# jaw outline (scan from the face centre outward to the first dark pixel), mirror axis
dk = L < 75
lab_, n_ = ndi.label(dk[360:520, 680:1000])
sz = np.bincount(lab_.ravel()); big_ = np.zeros_like(dk)
big_[360:520, 680:1000] = (sz[lab_] >= 150) & (lab_ > 0)
left = []; right = []
cx0 = 846
for y in range(380, 505):
    for x in range(cx0 - 15, 690, -1):
        if big_[y, x] and L[y, x - 1] < 90: left.append((x, y)); break
    for x in range(cx0 + 15, 990):
        if big_[y, x] and L[y, x + 1] < 90: right.append((x, y)); break
left = np.array(left, float); right = np.array(right, float)
skin = (R > 150) & (R - G > 12) & (R - B > 10) & (R - G < 95) & (R - B < 110)
box = np.zeros_like(skin); box[300:506, 700:975] = True
m = ndi.binary_closing(skin & box, iterations=2)
lab, n = ndi.label(m)
kf = np.bincount(lab[400:480, 790:890].ravel()[lab[400:480, 790:890].ravel() > 0]).argmax(); face = ndi.binary_fill_holes(lab == kf)
rr_ = []
for y in range(380, 505):
    xs_ = np.nonzero(face[y])[0]
    if len(xs_): rr_.append((xs_.max() + 1, y))
right = np.array(rr_, float)
def clean(P, y0, y1):
    P = P[(P[:, 1] >= y0) & (P[:, 1] <= y1)]
    for it in range(4):
        cc = np.polyfit(P[:, 1], P[:, 0], 3); r_ = P[:, 0] - np.polyval(cc, P[:, 1])
        P = P[np.abs(r_) < max(3, 2.5 * np.std(r_))]
    return P
def mirror(y0, y1):
    Lp = clean(left, y0, y1); Rp = clean(right, y0, y1); tr = cKDTree(Rp); best = None
    for phi in np.radians(np.arange(-12, 12.01, 0.1)):
        d = np.array([math.sin(phi), math.cos(phi)])
        for xc in np.arange(830, 862, 0.25):
            q = Lp - [xc, 450.0]; t = q @ d; M = [xc, 450.0] + 2 * np.outer(t, d) - q
            dd, _ = tr.query(M); s = np.mean(np.minimum(dd, 8) ** 2)
            if best is None or s < best[0]: best = (s, math.degrees(phi), xc)
    return dict(rms=math.sqrt(best[0]), phi_deg=best[1], xc_at_450=best[2])
jaw = mirror(440, 500); jaw2 = mirror(455, 500)
# axis tilt phi>0 = lower end to image-right; as a roll: + = image-right higher  -> roll = phi
roll['jaw_V_axis_440_500'] = jaw['phi_deg']; roll['jaw_V_axis_455_500'] = jaw2['phi_deg']
def axis_x(y): return jaw['xc_at_450'] + math.tan(math.radians(jaw['phi_deg'])) * (y - 450)
# lower-face landmarks
g = comps(L[395:440, 815:875] > 235, 815, 395, 3)
nose = (g[0]['cx'], g[0]['cy']) if g else None
sub = a[440:478, 800:895]; r, g_, b = [sub[..., i] for i in range(3)]
lip = (r > 170) & (r - g_ > 45) & (r - b > 40) & (g_ < 170)
lab, n = ndi.label(lip); big = np.argmax(np.bincount(lab.ravel())[1:]) + 1; ys, xs = np.nonzero(lab == big)
lipc = (float(xs.mean() + 800), float(ys.mean() + 440))
# septum ring: silver/dark ring pixels below the nose
sm = (L[420:450, 820:875] < 140) & (np.abs(R - B)[420:450, 820:875] < 30)
ys, xs = np.nonzero(sm); sept = (float(xs.mean() + 820), float(ys.mean() + 420))
# chin tip: lowest point of the jaw outline between the neck outlines
chin = None
for y in range(520, 480, -1):
    row = L[y, 825:870]
    # jaw line = dark run with face skin (bright) above
    xs_ = [x for x in range(825, 870) if L[y, x] < 80 and L[y - 3, x] > 180]
    if xs_: chin = (float(np.mean(xs_)), float(y)); break
eye_mid = ((eR['iris'][0] + eL['iris'][0]) / 2, (eR['iris'][1] + eL['iris'][1]) / 2)
turn = {}
for nm, p in [('eye_midpoint', eye_mid), ('nose_glint', nose), ('septum', sept), ('lip_centre', lipc),
              ('bites_mid', ((bites[0][0] + bites[1][0]) / 2, (bites[0][1] + bites[1][1]) / 2)), ('chin_tip', chin)]:
    if p: turn[nm] = round(p[0] - axis_x(p[1]), 2)
lower = [turn[k] for k in ('nose_glint', 'septum', 'lip_centre', 'bites_mid', 'chin_tip') if k in turn]
turn['lower_face_mean'] = round(float(np.mean(lower)), 2)
turn['lower_minus_eyes'] = round(turn['lower_face_mean'] - turn['eye_midpoint'], 2)
# cheek half-widths at the nose-glint row
yn = int(round(nose[1])) if nose else 412
lr = [p for p in left if p[1] == yn]; rr = [p for p in right if p[1] == yn]
if lr and rr:
    turn['cheek_halfwidths_from_axis'] = (round(axis_x(yn) - lr[0][0], 1), round(rr[0][0] - axis_x(yn), 1))
    if nose: turn['cheek_halfwidths_from_nose'] = (round(nose[0] - lr[0][0], 1), round(rr[0][0] - nose[0], 1))
# gaze
gz = {}
for nm, e, outer_is_left in [('hisR', eR, True), ('hisL', eL, False)]:
    xo = e['cl'][0] if outer_is_left else e['cr'][0]; xi = e['cr'][0] if outer_is_left else e['cl'][0]
    mid = (xo + xi) / 2; ic = e['iris'][0]
    nasal = (ic - mid) if outer_is_left else (mid - ic)
    gz[nm] = dict(iris=[round(v, 1) for v in e['iris']], outer=round(xo, 2), inner=round(xi, 2),
                  frac_from_outer=round((ic - xo) / (xi - xo), 3), nasal_offset_px=round(nasal, 2))
offR = eR['iris'][0] - (eR['cl'][0] + eR['cr'][0]) / 2
offL = eL['iris'][0] - (eL['cl'][0] + eL['cr'][0]) / 2
gz['conjugate_px_toward_image_right'] = round((offR + offL) / 2, 2)
gz['vergence_px_each_eye_nasal'] = round((offR - offL) / 2, 2)

roll = {k: round(v, 2) for k, v in roll.items()}
rigid = [roll[k] for k in ('iris_centres', 'outer_corners', 'inner_corners', 'opening_midpoints', 'bites', 'lobe_hoops') if k in roll]
out = dict(image=args.img, roll_deg=roll, roll_median_rigid=round(float(np.median(rigid)), 2),
           jaw_axis=dict(fit_440_500=jaw, fit_455_500=jaw2, x_at_y500=round(axis_x(500), 2)),
           landmarks=dict(iris_R=eR['iris'], iris_L=eL['iris'], corners_R=(eR['cl'], eR['cr']), corners_L=(eL['cl'], eL['cr']),
                          nose_glint=nose, septum=sept, lip_centre=lipc, bites=bites, chin_tip=chin, hoop_R=hR, hoop_L=hL),
           turn_px_from_jaw_axis=turn, gaze=gz)
s = json.dumps(out, indent=1, default=lambda o: [round(float(v), 2) for v in o])
if args.json: open(args.json, 'w').write(s)
print(s)
