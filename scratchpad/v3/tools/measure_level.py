#!/usr/bin/env python3
"""measure_level.py - roll / turn / gaze of a front view, same measures as the v3 measure step.

Usage: python3 measure_level.py IMG.png WORKPREFIX OUT.json [--pred-affine "a b c d e f"]
Needs landmarks_lv.py, face_outline.py and jaw_axis_lv.py next to it (runs them on IMG).
--pred-affine maps canon (fly_closed front) positions to this image, to place the small
search windows (lobe hoops, brow); omit it for the unlevelled front.
Roll sign: + = image-right side higher.
"""
import sys, os, json, math, subprocess, re
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
T = os.path.dirname(os.path.abspath(__file__))
img, wp, outp = sys.argv[1], sys.argv[2], sys.argv[3]
A = np.array([[1, 0, 0], [0, 1, 0]], float)
if '--pred-affine' in sys.argv:
    A = np.array([float(v) for v in sys.argv[sys.argv.index('--pred-affine') + 1].split()]).reshape(2, 3)
P = lambda p: (A[0, 0] * p[0] + A[0, 1] * p[1] + A[0, 2], A[1, 0] * p[0] + A[1, 1] * p[1] + A[1, 2])
run = lambda *a: subprocess.run([sys.executable] + list(a), capture_output=True, text=True, check=True).stdout
run(os.path.join(T, 'landmarks_lv.py'), img, wp)
run(os.path.join(T, 'face_outline.py'), img, wp)
mir = {}
for y0, y1 in [(440, 500), (455, 500)]:
    o = run(os.path.join(T, 'jaw_axis_lv.py'), img, '%s_%d_%d' % (wp, y0, y1), str(y0), str(y1), wp + '_face.json')
    m = re.search(r'rms ([\d.]+) phi_deg ([-\d.e]+) xc@450 ([\d.]+)', o)
    mir['%d_%d' % (y0, y1)] = dict(rms=round(float(m.group(1)), 2), phi_deg=round(float(m.group(2)), 2), xc_at_450=float(m.group(3)))
lm = json.load(open(wp + '_landmarks.json'))
a = np.asarray(Image.open(img).convert('RGB')).astype(float); L = a @ [0.299, 0.587, 0.114]
ang = lambda p, q: math.degrees(math.atan2(-(q[1] - p[1]), q[0] - p[0]))
r1 = lambda v: round(float(v), 1); r2 = lambda v: round(float(v), 2)
eR, eL = lm['hisR'], lm['hisL']
iR = (eR['iris_circle']['cx'], eR['iris_circle']['cy']); iL = (eL['iris_circle']['cx'], eL['iris_circle']['cy'])
oR, nR = eR['opening']['corner_left'], eR['opening']['corner_right']     # his right eye: outer = image-left corner
nL, oL = eL['opening']['corner_left'], eL['opening']['corner_right']
import cv2
def iris_lower_arc(box):
    """circle fit to the lower half of the iris rim only (never clipped by the lid)"""
    x0, x1, y0, y1 = box
    sub = a[y0:y1, x0:x1].astype(int); r_, g_, b_ = sub[..., 0], sub[..., 1], sub[..., 2]
    iris = (b_ > g_ + 18) & (r_ > g_ + 8) & (r_ < 170) & (b_ < 190)
    iris = ndi.binary_opening(iris)
    lab, n = ndi.label(iris); big = np.argmax(np.bincount(lab.ravel())[1:]) + 1; iris = ndi.binary_fill_holes(lab == big)
    ys, xs = np.nonzero(iris); cyc = ys.mean()
    bd = iris & ~ndi.binary_erosion(iris); by, bx = np.nonzero(bd)
    k = by > cyc + 1
    A_ = np.c_[2 * bx[k], 2 * by[k], np.ones(k.sum())]; bb = bx[k] ** 2 + by[k] ** 2
    cx, cy, c = np.linalg.lstsq(A_, bb, rcond=None)[0]
    return (float(cx + x0), float(cy + y0), float(math.sqrt(c + cx * cx + cy * cy)))
aR = iris_lower_arc((728, 832, 340, 405)); aL = iris_lower_arc((856, 956, 330, 398))
midR = ((oR[0] + nR[0]) / 2, (oR[1] + nR[1]) / 2); midL = ((oL[0] + nL[0]) / 2, (oL[1] + nL[1]) / 2)
def near(c, pts):
    return min(pts, key=lambda q: math.hypot(q[0] - c[0], q[1] - c[1]))
cand_b = [(b['cx'], b['cy']) for b in lm['bites'] if 8 <= b['n'] <= 40]
bites = [near(P((823.7, 472.3)), cand_b), near(P((857.2, 469.4)), cand_b)] if len(cand_b) >= 2 else []
def blob(c, hw, hh, thr=90):
    x, y = int(round(c[0])), int(round(c[1]))
    sub = L[y - hh:y + hh + 1, x - hw:x + hw + 1] < thr
    lab, n = ndi.label(sub)
    if n == 0: return None
    k = np.argmax(np.bincount(lab.ravel())[1:]) + 1
    ys, xs = np.nonzero(lab == k)
    return (float(xs.mean() + x - hw), float(ys.mean() + y - hh))
hoop9 = blob(P((732, 449)), 11, 14); hoop7 = blob(P((960, 429)), 11, 14)
# chin tip: lowest point of the top edge of the jaw line near the centre
tops = []
for x in range(815, 880):
    col = L[480:530, x]; d = np.nonzero(col < 85)[0]
    if len(d): tops.append((x, 480 + d[0]))
tops = np.array(tops, float); k = np.argmax(tops[:, 1])
sel = tops[max(k - 6, 0):k + 7]; pf = np.polyfit(sel[:, 0], sel[:, 1], 2)
chin = (-pf[1] / (2 * pf[0]), np.polyval(pf, -pf[1] / (2 * pf[0])))
# jaw V side lines (y 452-492) and their bisector
fo = json.load(open(wp + '_face.json'))['rows']
lp = np.array([(v[0], int(k)) for k, v in fo.items() if 452 <= int(k) <= 492], float)
rp = np.array([(v[1], int(k)) for k, v in fo.items() if 452 <= int(k) <= 492], float)
sl_l = np.polyfit(lp[:, 1], lp[:, 0], 1)[0]; sl_r = np.polyfit(rp[:, 1], rp[:, 0], 1)[0]
bis = (math.degrees(math.atan(sl_l)) + math.degrees(math.atan(sl_r))) / 2.0   # + = lower end to image-right
roll = {'iris_circle_centres': r2(ang(iR, iL)), 'iris_lower_arc_centres': r2(ang(aR[:2], aL[:2])), 'eye_corners_outer': r2(ang(oR, oL)), 'eye_corners_inner': r2(ang(nR, nL)),
        'eye_opening_midpoints': r2(ang(midR, midL)), 'vampire_bites': r2(ang(*bites)) if len(bites) == 2 else None,
        'lobe_hoops': r2(ang(hoop9, hoop7)) if hoop9 and hoop7 else None,
        'mouth_corners': r2(ang(lm['lips']['left'], lm['lips']['right'])),
        'jaw_mirror_axis_y440_500': mir['440_500']['phi_deg'], 'jaw_mirror_axis_y455_500': mir['455_500']['phi_deg'],
        'jaw_V_side_line_bisector_y452_492': r2(bis)}
core = [roll[k] for k in ['iris_lower_arc_centres', 'eye_corners_outer', 'eye_corners_inner', 'eye_opening_midpoints', 'vampire_bites', 'lobe_hoops'] if roll[k] is not None]
# turn: offsets from the jaw mirror axis (y 440-500 fit)
phi = math.radians(mir['440_500']['phi_deg']); xc = mir['440_500']['xc_at_450']
ax = lambda y: xc + math.tan(phi) * (y - 450)
glint = max(lm['nose_glint'], key=lambda c: c['n']); sep = lm['septum_dark'][0]
eyemid = ((iR[0] + iL[0]) / 2, (iR[1] + iL[1]) / 2)
bm = ((bites[0][0] + bites[1][0]) / 2, (bites[0][1] + bites[1][1]) / 2)
offs = {'eye_midpoint': r1(eyemid[0] - ax(eyemid[1])), 'nose_glint': r1(glint['cx'] - ax(glint['cy'])), 'septum_dark_centroid': r1(sep['cx'] - ax(sep['cy'])),
        'lip_centroid': r1(lm['lips']['cx'] - ax(lm['lips']['cy'])), 'bites_mid': r1(bm[0] - ax(bm[1])), 'chin_tip': r1(chin[0] - ax(chin[1]))}
low = [offs[k] for k in ['nose_glint', 'septum_dark_centroid', 'lip_centroid', 'bites_mid', 'chin_tip']]
# cheek half-widths at the eye-glint row from the axis and from the glint
yg = int(round(glint['cy'])); row = fo.get(str(yg))
cheeks = {'row': yg, 'from_axis': [r1(ax(yg) - row[0]), r1(row[1] - ax(yg))], 'from_nose_glint': [r1(glint['cx'] - row[0]), r1(row[1] - glint['cx'])]} if row else None
def frac(o, i, p):
    v = np.subtract(i, o); w = np.subtract(p, o); t = float(np.dot(w, v) / np.dot(v, v)); return t, float(np.linalg.norm(v))
tR, LR = frac(oR, nR, iR); tL, LL = frac(oL, nL, iL)
gaze = {'his_R_fraction_from_outer': round(tR, 3), 'his_R_nasal_px': r1((tR - 0.5) * LR), 'his_L_fraction_from_outer': round(tL, 3), 'his_L_nasal_px': r1((tL - 0.5) * LL),
        'vergence_px_each_eye': r1(((tR - 0.5) * LR + (tL - 0.5) * LL) / 2), 'conjugate_px_toward_image_right': r1(((tR - 0.5) * LR - (tL - 0.5) * LL) / 2)}
res = {'image': img, 'roll_deg': roll, 'roll_median_rigid_features': r2(np.median(core)),
       'jaw_mirror_axis': mir, 'turn_offsets_px_from_jaw_axis': offs, 'lower_face_mean_offset_px': r1(np.mean(low)),
       'turn_estimate_deg': r1(math.degrees(math.asin(max(-1, min(1, np.mean(low) / 100.0))))), 'cheeks': cheeks, 'gaze': gaze,
       'points': {'iris_lower_arc_R': [r1(v) for v in aR], 'iris_lower_arc_L': [r1(v) for v in aL], 'iris_R': [r1(v) for v in iR], 'iris_L': [r1(v) for v in iL], 'eye_R_outer_inner': [oR, nR], 'eye_L_inner_outer': [nL, oL],
                  'bites': [[r1(v) for v in b] for b in bites], 'hoop9': [r1(v) for v in hoop9] if hoop9 else None, 'hoop7': [r1(v) for v in hoop7] if hoop7 else None,
                  'nose_glint': [r1(glint['cx']), r1(glint['cy'])], 'septum_dark': [r1(sep['cx']), r1(sep['cy'])], 'lips': [r1(lm['lips']['cx']), r1(lm['lips']['cy'])],
                  'chin_tip': [r1(chin[0]), r1(chin[1])]}}
json.dump(res, open(outp, 'w'), indent=1)
print(json.dumps(res, indent=1))
