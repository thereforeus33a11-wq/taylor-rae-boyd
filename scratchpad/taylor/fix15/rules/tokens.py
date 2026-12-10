"""Colour tokens for RULES_V15: measures the v14 art's pale and tan anchors per view and derives PALE_R and MED.
usage: python3 tokens.py
"""
import numpy as np, colorsys, cv2
from measure_v14 import ld, FILES
from probe import classes


def lab(rgb):
    c = np.asarray(rgb, float) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    X = M @ c / np.array([0.95047, 1, 1.08883])
    f = np.where(X > 0.008856, np.cbrt(X), 7.787 * X + 16 / 116)
    return np.round((116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])), 1)


def hx(c):
    return '#' + ''.join(f'{int(round(v)):02X}' for v in c)


REG = dict(front=[(650, 1060, 760, 1150), (860, 1060, 960, 1150), (700, 520, 900, 600)],
           back=[(660, 960, 800, 1060), (880, 960, 1000, 1060)],
           herleft=[(720, 1000, 840, 1090), (690, 520, 760, 600)],
           herright=[(823, 1000, 943, 1090), (903, 520, 973, 600)])
TREG = dict(front=[(560, 700, 1100, 980)], back=[(560, 880, 1100, 930)], herleft=[(650, 640, 950, 960)],
            herright=[(713, 640, 1013, 960)])

if __name__ == '__main__':
    TAN = np.array([227, 160, 136.])        # RULES_J J0 TAN lit (art measured: tool anchor 226,160,135)
    PR = np.array([248, 197, 181.])         # RULES_J J0 PALE_R lit
    for v in ['front', 'back', 'herleft', 'herright']:
        b = cv2.medianBlur(ld(FILES[v][1]).astype(np.uint8), 5).astype(float)
        pale, tan, ink, fg = classes(b)
        gr = b[..., 1] / np.maximum(b[..., 0], 1)
        lum = b @ np.array([0.299, 0.587, 0.114])
        m = np.zeros(pale.shape, bool)
        for x0, y0, x1, y1 in REG[v]:
            m[y0:y1, x0:x1] = True
        m &= pale & (gr < 0.88)
        t = np.zeros(pale.shape, bool)
        for x0, y0, x1, y1 in TREG[v]:
            t[y0:y1, x0:x1] = True
        t &= tan
        out = []
        for nm, mm in (('pale', m), ('tan', t)):
            L = lum[mm]
            for q in (90, 15):
                sel = mm & (np.abs(lum - np.percentile(L, q)) < 2)
                rgb = np.median(b[sel], 0)
                out.append(f'{nm} p{q} {tuple(int(x) for x in rgb)}')
        print(v, ' | '.join(out))
    print()
    for e in (0.4,):
        MED = PR * (TAN / PR) ** e
        print('MED lit', hx(MED), np.round(MED), 'Lab', lab(MED))
    print('PALE_R lit', hx(PR), 'Lab', lab(PR), '| TAN lit', hx(TAN), 'Lab', lab(TAN))
    CUR = np.array([241, 209, 178.])   # freckle tool TAN_ANCHORS pale_lit (v14 art, all views)
    CURs = np.array([185, 150, 119.])
    TANs = np.array([180, 111, 87.])
    for nm, T in (('PALE_R', PR), ('MED', PR * (TAN / PR) ** 0.4)):
        k = T / CUR
        print(nm, 'multiplier k on current pale', np.round(k, 3), '-> shade example', np.round(CURs * k), hx(CURs * k), 'Lab', lab(CURs * k))
    for nm, base in (('PALE_R', PR), ('MED', PR * (TAN / PR) ** 0.4), ('TAN', TAN)):
        for st, typ in ((1.0, (0.867, 0.826, 0.802)),):
            pass
    print('hue (Lab deg): PALE_R', np.degrees(np.arctan2(lab(PR)[2], lab(PR)[1])).round(1),
          'MED', np.degrees(np.arctan2(lab(PR * (TAN / PR) ** 0.4)[2], lab(PR * (TAN / PR) ** 0.4)[1])).round(1),
          'TAN', np.degrees(np.arctan2(lab(TAN)[2], lab(TAN)[1])).round(1),
          'current pale', np.degrees(np.arctan2(lab(CUR)[2], lab(CUR)[1])).round(1))
    print('current pale lit', hx(CUR), 'Lab', lab(CUR), '| current pale shade', hx(CURs), 'Lab', lab(CURs), '| tan shade', hx(TANs), 'Lab', lab(TANs))
    MED = PR * (TAN / PR) ** 0.4
    print('MED/TAN multiplier (to paint MED from a TAN pixel):', np.round(MED / TAN, 3), ' TAN shade -> MED shade', np.round(TANs * MED / TAN), hx(TANs * MED / TAN))
    print('PALM/SOLE on TAN lit', hx(TAN * np.array([1.05, 1.24, 1.28])))
