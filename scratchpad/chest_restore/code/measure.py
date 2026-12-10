"""Measurements of each candidate against the owner's 51489, all in the T frame (final_E2_MB / T5 pixels).
51489 values are mapped S->T with T5's own transform (x' = 120 + 830.5 + k(x-830.5), y' = 536 + k(y-536), k = 1.21489).
Bust outer edges / fullest row: per row, the darkest line (the breast's outer contour) in a window beside each sleeve seam
(Gaussian sigma 2 luminance); fullest row = mean of the rows whose width is within 2 px of the max.
Lower contour: the darkest row (tee shadow under the bust) at each breast's centre column and at the centre line.
usage: measure.py name=path [name=path ...]   (writes cand/measure.json and cand/overlays/<name>.png)"""
import sys, os, json
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/work/tools')
from common import *
from PIL import ImageDraw

E = load(E2MB)
figE = fig_mask_T(E)

def runs(row):
    d = np.diff(np.r_[0, row.astype(np.int8), 0]); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))

def torso_rows(fig, y0, y1, cx=950):
    """torso span per row (the run holding the centre line), and the arm gaps beside it"""
    out = {}
    for y in range(y0, y1 + 1, 10):
        rs = runs(fig[y]); tor = [r for r in rs if r[0] <= cx < r[1]]
        if tor: out[y] = [int(tor[0][0]), int(tor[0][1]), int(tor[0][1] - tor[0][0])]
    return out

def armpits(fig):
    """first row (from the top) where background opens between arm and torso, each side; ring-inclusive apex"""
    res = {}
    for side in ('L', 'R'):
        for y in range(820, 960):
            rs = runs(fig[y])
            if len(rs) >= 2:
                tor = [r for r in rs if r[0] <= 950 < r[1]]
                if not tor: continue
                t = tor[0]
                if side == 'L' and any(r[1] <= t[0] for r in rs):
                    gap = [r for r in rs if r[1] <= t[0]][-1]; res['L'] = [int((gap[1] + t[0]) / 2), y]; break
                if side == 'R' and any(r[0] >= t[1] for r in rs):
                    gap = [r for r in rs if r[0] >= t[1]][0]; res['R'] = [int((t[1] + gap[0]) / 2), y]; break
    return res

def navel(a):
    """the lower ball of the navel ring (the bead sitting in the navel), read by eye on work/z_nav_E.png (T 945, 1099);
    the navel lies outside every candidate's changed region, so it is the same pixel in all of them"""
    return [945, 1099]

def shoulder_top_R(fig):
    x = int(round(950.5 + 180 * K)); return [x, int(np.argmax(fig[400:1000, x]) + 400)]

def bust(a, yr=(700, 900)):
    g = cv2.GaussianBlur(a.mean(2), (0, 0), 2)
    rows = {}
    for y in range(yr[0], yr[1] + 1, 2):
        L = 650 + int(np.argmin(g[y, 650:790])); R = 1110 + int(np.argmin(g[y, 1110:1260]))
        rows[y] = (L, R)
    ys = np.array(sorted(rows)); Ls = np.array([rows[y][0] for y in ys]); Rs = np.array([rows[y][1] for y in ys])
    Wd = Rs - Ls
    sel = (ys >= 740) & (ys <= 880)
    wmax = Wd[sel].max(); full = sel & (Wd >= wmax - 2)
    fy = float(ys[full].mean()); L = float(np.median(Ls[full])); R = float(np.median(Rs[full]))
    cx = (L + R) / 2; Wb = R - L
    low = {}
    for nm, x in (('L', cx - Wb / 4), ('C', cx), ('R', cx + Wb / 4)):
        col = g[int(fy) + 25:int(fy) + 150, int(x) - 3:int(x) + 4].mean(1)
        low[nm] = float(int(fy) + 25 + int(np.argmin(col)))
    return dict(outer_L=L, outer_R=R, width=Wb, centre_x=cx, fullest_y=fy, lower_contour=low,
                contour={int(y): [int(rows[y][0]), int(rows[y][1])] for y in ys[::5]})

def s2tp(x, y):
    X, Y = s2t(x, y); return [round(float(X), 1), round(float(Y), 1)]

# ---- 51489 reference, measured in S (see BUILD.md) and mapped to T
REF_S = dict(outer_L=(619, 760), outer_R=(1032, 760), fullest_y=760, underbust_centre_y=815, top_of_bulge_y=692,
             outer_lower_meets_armpit_L=(640, 825), outer_lower_meets_armpit_R=(1012, 823), armpit_L=(642, 840),
             armpit_R=(1009, 834), navel=(826, 997), shoulder_top_R=(1010.5, 543), centre_x=825.5)
ref = {}
ref['outer_L'] = s2tp(*REF_S['outer_L'])[0]; ref['outer_R'] = s2tp(*REF_S['outer_R'])[0]
ref['width'] = round(ref['outer_R'] - ref['outer_L'], 1); ref['fullest_y'] = s2tp(0, 760)[1]
ref['underbust_centre_y'] = s2tp(0, 815)[1]; ref['top_of_bulge_y'] = s2tp(0, 692)[1]
ref['armpit_L'] = s2tp(*REF_S['armpit_L']); ref['armpit_R'] = s2tp(*REF_S['armpit_R'])
ref['navel'] = s2tp(*REF_S['navel']); ref['shoulder_top_R'] = s2tp(*REF_S['shoulder_top_R'])
ref['centre_x'] = s2tp(825.5, 0)[0]
ref['outer_L_outside_armpit'] = round(ref['armpit_L'][0] - ref['outer_L'], 1)
ref['outer_R_outside_armpit'] = round(ref['outer_R'] - ref['armpit_R'][0], 1)
sh, nv = ref['shoulder_top_R'][1], ref['navel'][1]
ref['fullest_rel_shoulder_to_navel'] = round((ref['fullest_y'] - sh) / (nv - sh), 4)
ref['underbust_rel_shoulder_to_navel'] = round((ref['underbust_centre_y'] - sh) / (nv - sh), 4)
ref['fullest_above_armpit'] = round((ref['armpit_L'][1] + ref['armpit_R'][1]) / 2 - ref['fullest_y'], 1)
ref['width_over_armpit_span'] = round(ref['width'] / (ref['armpit_R'][0] - ref['armpit_L'][0]), 4)
ref['note'] = ('51489 is a loose tied blouse over the bust: outer edges and fullest row from its own contour lines '
               '(work/z_51489_L/R.png), underbust = the cleavage bottom at the knot (S y 815). Under a crew-neck tee '
               'the visible lower contour is the tee shadow line, which sits below the true underbust.')

res = dict(frame='T (final_E2_MB, 1936x2903)', k=K, ref_51489_in_T=ref, ref_51489_in_S=REF_S, candidates={})
base_arm = armpits(figE); base_nav = navel(E); base_sh = shoulder_top_R(figE)
os.makedirs(CR + 'cand/overlays', exist_ok=True)
for arg in sys.argv[1:]:
    name, path = arg.split('=', 1)
    a = load(path); fig = fig_mask_T(a)
    b = bust(a)
    arm = armpits(fig); nav = navel(a); shT = shoulder_top_R(fig)
    sh, nv = shT[1], nav[1]
    d = np.abs(a - E).max(2) > 0
    ys, xs = np.where(d)
    r = dict(file=path, bust=b,
             armpit_L=arm.get('L'), armpit_R=arm.get('R'), navel=nav, shoulder_top_R=shT,
             outer_L_outside_armpit=round(arm['L'][0] - b['outer_L'], 1) if 'L' in arm else None,
             outer_R_outside_armpit=round(b['outer_R'] - arm['R'][0], 1) if 'R' in arm else None,
             width_vs_51489=round(b['width'] / ref['width'], 4),
             fullest_minus_51489=round(b['fullest_y'] - ref['fullest_y'], 1),
             centre_x_minus_body_centre=round(b['centre_x'] - (DX + CX), 1),
             fullest_rel_shoulder_to_navel=round((b['fullest_y'] - sh) / (nv - sh), 4),
             lower_contour_rel_shoulder_to_navel=round((b['lower_contour']['C'] - sh) / (nv - sh), 4),
             fullest_above_armpit=round((arm['L'][1] + arm['R'][1]) / 2 - b['fullest_y'], 1) if len(arm) == 2 else None,
             width_over_armpit_span=round(b['width'] / (arm['R'][0] - arm['L'][0]), 4) if len(arm) == 2 else None,
             centre_dip_of_lower_contour=round(b['lower_contour']['C'] - (b['lower_contour']['L'] + b['lower_contour']['R']) / 2, 1),
             tee_side_silhouette=torso_rows(fig, 880, 1060),
             tee_side_silhouette_same_as_E2MB=torso_rows(fig, 880, 1060) == torso_rows(figE, 880, 1060),
             changed_px=int(d.sum()),
             changed_bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None)
    res['candidates'][name] = r
    # overlay
    im = Image.fromarray(np.clip((a - 12) * 2.2, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    for y, (L, R) in b['contour'].items(): dr.rectangle([L - 1, y - 1, L + 1, y + 1], outline=(255, 0, 0)); dr.rectangle([R - 1, y - 1, R + 1, y + 1], outline=(255, 0, 0))
    dr.line([(b['outer_L'], b['fullest_y']), (b['outer_R'], b['fullest_y'])], fill=(0, 255, 0))
    dr.line([(ref['outer_L'], ref['fullest_y'] + 3), (ref['outer_R'], ref['fullest_y'] + 3)], fill=(255, 0, 255))
    for nm, x in (('L', b['centre_x'] - b['width'] / 4), ('C', b['centre_x']), ('R', b['centre_x'] + b['width'] / 4)):
        yv = b['lower_contour'][nm]; dr.line([(x - 12, yv), (x + 12, yv)], fill=(0, 255, 255), width=2)
    dr.line([(ref['outer_L'] - 10, ref['underbust_centre_y']), (ref['outer_R'] + 10, ref['underbust_centre_y'])], fill=(255, 0, 255))
    for k_, v in arm.items(): dr.ellipse([v[0] - 4, v[1] - 4, v[0] + 4, v[1] + 4], outline=(255, 255, 0))
    im.crop((560, 520, 1340, 1120)).save(CR + 'cand/overlays/%s.png' % name)
json.dump(res, open(CR + 'cand/measure.json', 'w'), indent=1)
for n, r in res['candidates'].items():
    b = r['bust']
    print(n, 'W %.1f (x%.3f of 51489 %.1f)  L %.1f R %.1f  fullest %.1f (51489 %.1f)  lower L/C/R %s  outL/outR vs armpit %s/%s  rel %.3f (51489 %.3f) changed %d bbox %s sides_same %s' % (
        b['width'], r['width_vs_51489'], ref['width'], b['outer_L'], b['outer_R'], b['fullest_y'], ref['fullest_y'],
        [b['lower_contour'][k] for k in 'LCR'], r['outer_L_outside_armpit'], r['outer_R_outside_armpit'],
        r['fullest_rel_shoulder_to_navel'], ref['fullest_rel_shoulder_to_navel'], r['changed_px'], r['changed_bbox'], r['tee_side_silhouette_same_as_E2MB']))
print('ref', json.dumps({k: v for k, v in ref.items() if k != 'note'}))
