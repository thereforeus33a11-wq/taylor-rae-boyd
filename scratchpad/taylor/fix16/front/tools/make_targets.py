#!/usr/bin/env python3
"""make_targets.py - square-on target landmarks at v14's scale.

Method (all numbers from measure/v14_landmarks.json):
1. Face frame: rotate every v14 landmark by -roll (+4.99 deg) about the iris
   midpoint, so the eye line is level. u = x from the face midline (iris
   midpoint), v = y below the eye line.
2. Symmetrise each L/R pair about u = 0: |u| = mean of the two sides,
   v = mean of the two sides. Where one side is hidden (eye_L.in), the visible
   side is used. Single features (nose tip, mouth centre, chin) go to u = 0.
3. Place the face frame with the midline on the figure axis x = 800 and the
   eye line at the v14 iris midpoint height (y 270.6), so the eyes move least.
4. Gaze: each iris goes to the centre of its (symmetric) eye opening.
5. Face outline: mean half-width of the two sides at every height (keeps
   v14's blunt chin, about 8 px flat at the bottom). target_outline.csv also
   gives half_taper, a sharper straight V from the mouth line to the chin.
The neck and notch stay as they are (already centred on x = 800).

Writes measure/target_landmarks.json (straight.py format) and
measure/target_outline.csv (half-widths of the face at each height).
Usage: python make_targets.py
"""
import csv
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MD = os.path.join(HERE, '..', 'measure')
AXIS = 800.0


def interp_x(poly, y):
    pts = sorted(poly, key=lambda p: p[1])
    ys = [p[1] for p in pts]
    if y < ys[0] or y > ys[-1]:
        return None
    return float(np.interp(y, ys, [p[0] for p in pts]))


def main():
    lm = json.load(open(os.path.join(MD, 'v14_landmarks.json')))
    cL, cR = lm['iris_L']['c'], lm['iris_R']['c']
    mid = [(cL[0] + cR[0]) / 2, (cL[1] + cR[1]) / 2]
    roll = math.degrees(math.atan2(cR[1] - cL[1], cR[0] - cL[0]))
    a = math.radians(-roll)

    def F(p):   # image -> face frame (u, v)
        x, y = p[0] - mid[0], p[1] - mid[1]
        return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))

    def I(u, v):   # face frame -> target image coordinates
        return [round(AXIS + u, 1), round(mid[1] + v, 1)]

    rep = {}
    t = {'image': 'TARGET for the square-on front face (not an image)',
         'notes': 'Built by tools/make_targets.py from v14_landmarks.json: de-rolled by %.2f deg about the iris midpoint (%.1f, %.1f), symmetrised about the face midline, midline put on x = 800, eye line kept at y %.1f. v14 scale kept.' % (-roll, mid[0], mid[1], mid[1]),
         'axis_x': AXIS}

    def pair(kL, kR):
        uL, vL = F(kL)
        uR, vR = F(kR)
        return (abs(uL) + abs(uR)) / 2, (vL + vR) / 2, (uL, vL, uR, vR)

    # eye openings: outer corners from both; inner from the visible R eye only
    uo, vo, ro = pair(lm['eye_L']['out'], lm['eye_R']['out'])
    uiR, viR = F(lm['eye_R']['in'])
    ui, vi = uiR, viR
    ut, vt, _ = pair(lm['eye_L']['top'], lm['eye_R']['top'])
    ub, vb, _ = pair(lm['eye_L']['bot'], lm['eye_R']['bot'])
    uw, vw, rw = pair(lm['eye_L']['wing'], lm['eye_R']['wing'])
    ucen = (ui + uo) / 2
    rep['eye'] = dict(outer=ro, inner_R=(uiR, viR), inner_L_est=F(lm['eye_L']['in']), wing=rw)
    t['iris_L'] = {'c': I(-ucen, 0.0), 'w': 28.0, 'h': 20.0}
    t['iris_R'] = {'c': I(ucen, 0.0), 'w': 28.0, 'h': 20.0}
    t['eye_L'] = {'out': I(-uo, vo), 'in': I(-ui, vi), 'top': I(-ucen, vt), 'bot': I(-ucen, vb), 'wing': I(-uw, vw)}
    t['eye_R'] = {'in': I(ui, vi), 'out': I(uo, vo), 'top': I(ucen, vt), 'bot': I(ucen, vb), 'wing': I(uw, vw)}
    ubo, vbo, rbo = pair(lm['brow_L']['out'], lm['brow_R']['out'])
    ubi, vbi, rbi = pair(lm['brow_L']['in'], lm['brow_R']['in'])
    rep['brow'] = dict(outer=rbo, inner=rbi)
    t['brow_L'] = {'out': I(-ubo, vbo), 'in': I(-ubi, vbi)}
    t['brow_R'] = {'in': I(ubi, vbi), 'out': I(ubo, vbo)}
    ut_, vt_ = F(lm['nose']['tip'])
    ud_, vd_ = F(lm['nose']['dash'])
    rep['nose'] = dict(tip=(ut_, vt_), dash=(ud_, vd_))
    t['nose'] = {'tip': I(0.0, vt_), 'dash': I(ud_ - ut_, vd_)}
    umL, vmL = F(lm['mouth']['L'])
    umR, vmR = F(lm['mouth']['R'])
    hw = (umR - umL) / 2
    vm = (vmL + vmR) / 2
    rep['mouth'] = dict(L=(umL, vmL), R=(umR, vmR))
    t['mouth'] = {'L': I(-hw, vm), 'R': I(hw, vm)}
    uc, vc = F(lm['chin'])
    rep['chin'] = (uc, vc)
    t['chin'] = I(0.0, vc)
    # outline half-widths in the face frame
    fL = [F(p) for p in lm['face_L']]
    fR = [F(p) for p in lm['face_R']]
    fLp = [(-u, v) for u, v in fL]
    fRp = [(u, v) for u, v in fR]
    rows = []
    vlo = max(min(v for _, v in fLp), min(v for _, v in fRp))
    for v in list(np.arange(math.ceil(vlo), vc - 2, 4.0)) + [vc - 1.0]:
        xl = interp_x([(u, vv) for u, vv in fLp], v)
        xr = interp_x([(u, vv) for u, vv in fRp], v)
        if xl is None or xr is None:
            continue
        rows.append(dict(v=round(float(v), 1), y_target=round(mid[1] + v, 1), half_L=round(xl, 1), half_R=round(xr, 1),
                         half_mean=round((xl + xr) / 2, 1)))
    # Target = mean of the two sides at every height. The mean is the same
    # whether it is taken about the face midline or about the chin, so v14's
    # off-centre chin does not distort it. v14's chin is blunt (about 14 px
    # wide 1 px above its lowest row), and the mean keeps that. A sharper V
    # (straight taper from the mouth line to the chin) is given as an
    # alternative column, half_taper.
    hm = float(np.interp(vm, [r['v'] for r in rows], [r['half_mean'] for r in rows]))
    for r in rows:
        r['half_target'] = r['half_mean']
        r['half_taper'] = r['half_mean'] if r['v'] <= vm else round(hm * (vc - r['v']) / (vc - vm), 1)
    t['face_L'] = [I(-r['half_target'], r['v']) for r in rows] + [I(-4.0, vc), t['chin']]
    t['face_R'] = [I(r['half_target'], r['v']) for r in rows] + [I(4.0, vc), t['chin']]
    rep['jaw_taper'] = dict(mouth_v=vm, half_at_mouth=hm, chin_v=vc,
                            angle_below_horizontal_deg=math.degrees(math.atan2(vc - vm, hm)))
    t['neck_L'] = lm['neck_L']
    t['neck_R'] = lm['neck_R']
    t['notch'] = lm['notch']
    with open(os.path.join(MD, 'target_landmarks.json'), 'w') as f:
        json.dump(t, f, indent=1)
    with open(os.path.join(MD, 'target_outline.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print('roll %.3f deg, iris midpoint (%.2f, %.2f), IOD %.2f' % (roll, mid[0], mid[1], math.hypot(cR[0] - cL[0], cR[1] - cL[1])))
    print('face frame (u from midline, v below eye line):')
    for k, v in rep.items():
        print('  %-6s %s' % (k, json.dumps(v, default=lambda z: round(float(z), 2))))
    print('outline half-widths (face frame):')
    for r in rows:
        print('  v %6.1f  y %6.1f  L %6.1f  R %6.1f  mean/target %6.1f  taper %6.1f' % (r['v'], r['y_target'], r['half_L'], r['half_R'], r['half_target'], r['half_taper']))
    print(json.dumps({k: v for k, v in t.items() if k not in ('face_L', 'face_R', 'notes')}, indent=None))


if __name__ == '__main__':
    main()
