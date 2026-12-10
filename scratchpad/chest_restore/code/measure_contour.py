"""Add to cand/measure.json: each candidate's outer bust contour against 51489's, row by row (S rows mapped to T)."""
import json
from common import *
m = json.load(open(CR + 'cand/measure.json'))
o = load(ORIG); go = cv2.GaussianBlur(o.mean(2), (0, 0), 1.5)
ref = {}
for yS in range(700, 829, 8):
    L = 590 + int(np.argmin(go[yS, 590:690])); R = 960 + int(np.argmin(go[yS, 960:1070]))
    ref[yS] = (L, R)
out = {}
for name, c in m['candidates'].items():
    a = load(c['file']); g = cv2.GaussianBlur(a.mean(2), (0, 0), 2)
    rows = []
    for yS, (Ls, Rs) in ref.items():
        yT = int(round(s2t(0, yS)[1]))
        L = 650 + int(np.argmin(g[yT, 650:790])); R = 1110 + int(np.argmin(g[yT, 1110:1260]))
        rL = s2t(Ls, yS)[0]; rR = s2t(Rs, yS)[0]
        rows.append(dict(row_T=yT, row_S=yS, L_T=L, L_51489_T=round(float(rL), 1), dL=round(float(L - rL), 1),
                         R_T=R, R_51489_T=round(float(rR), 1), dR=round(float(R - rR), 1)))
    use = [r for r in rows if r['row_S'] <= 796]   # below S 800 the outer contour runs into the armpit fold: detector unreliable
    dL = np.array([r['dL'] for r in use]); dR = np.array([r['dR'] for r in use])
    out[name] = dict(rows=rows, mean_abs_dL=round(float(np.abs(dL).mean()), 1), mean_abs_dR=round(float(np.abs(dR).mean()), 1),
                     mean_dL=round(float(dL.mean()), 1), mean_dR=round(float(dR.mean()), 1))
    print(name, 'outer contour vs 51489 over S rows 700-796: mean |dL| %.1f (mean %.1f), mean |dR| %.1f (mean %.1f) T px' % (
        out[name]['mean_abs_dL'], out[name]['mean_dL'], out[name]['mean_abs_dR'], out[name]['mean_dR']))
m['outer_contour_vs_51489'] = dict(note='T px; negative dL / positive dR = wider than 51489 on that side; means over S rows 700-796 '
                                   '(rows 804-828 listed but not averaged: there the contour enters the armpit fold and the detector jumps). Darkest-line detector; '
                                   'for W_grok the grok rim light makes the detector less reliable below the fullest row.', per_candidate=out)
json.dump(m, open(CR + 'cand/measure.json', 'w'), indent=1)
