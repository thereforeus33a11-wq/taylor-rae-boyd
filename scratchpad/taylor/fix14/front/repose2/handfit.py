import numpy as np, sys
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose2/')
from seg2 import ld
def runs(L, y, a, b, thr=80):
    d = L[y, a:b] < thr; out = []; x = 0
    while x < len(d):
        if d[x]:
            s = x
            while x < len(d) and d[x]: x += 1
            out.append((a + s + a + x - 1) / 2)
        else: x += 1
    return out
def outlines(L, ys, a, b):
    P = []
    for y in ys:
        r = runs(L, y, a, b)
        if len(r) >= 2: P.append((y, r[0], r[-1]))
    P = np.array(P)
    kl = np.polyfit(P[:, 0], P[:, 1], 1); kr = np.polyfit(P[:, 0], P[:, 2], 1)
    return kl, kr
F = ld('stage4_C.png').mean(2); Bk = ld('in/back_m_c.png').mean(2)
res = {}
for side, (fa, fb), (ba, bb) in (('L', (470, 583), (400, 545)), ('R', (1022, 1130), (1050, 1180))):
    ys_f = range(960, 1031, 2); ys_b = range(950, 1016, 2)
    fl, fr = outlines(F, ys_f, fa, fb)
    bl, br = outlines(Bk, ys_b, ba, bb)
    fc = (fl + fr) / 2; fw = fr - fl; bc = (bl + br) / 2; bw = br - bl
    yf = 1020.0
    wf = np.polyval(fw, yf)
    yb = (wf - bw[1]) / bw[0]
    th = np.degrees(np.arctan(fc[0]) - np.arctan(bc[0]))
    res[side] = dict(Pf=(float(np.polyval(fc, yf)), yf), Pb=(float(np.polyval(bc, yb)), float(yb)), theta=float(th),
                     wf=float(wf), slope_f=float(fc[0]), slope_b=float(bc[0]), wslope_f=float(fw[0]), wslope_b=float(bw[0]))
    print(side, res[side])
import json; json.dump(res, open('gen/handfit.json', 'w'), indent=1)
