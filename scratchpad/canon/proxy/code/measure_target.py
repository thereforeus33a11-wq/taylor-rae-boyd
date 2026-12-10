"""W2 part 2, step 1 (here, code only): the proxy body's target, measured on the picked art.

Target = his clothed outline (inner edge of the sticker outline) minus fabric, with the allowances of BARS_PROXY.md.
Writes canon/proxy/target/{target_mask.png (1-bit, full frame), zones.png, target.json, preview_target.png}.
Only masks and numbers leave this machine for the pod; the art itself never goes there.
"""
import sys, json
import numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/found/code')
from common import load_rgb, FINAL, md5, save_json, save_png, out_path
from detect import Frame

A = json.load(open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/found/anchors_v2.json'))
rgb = load_rgb(FINAL)
fr = Frame(rgb)
H, W = fr.H, fr.W
inner = fr.inner.copy()
L, C = fr.L, fr.C
CX = 950.5

# ---------- metal spikes and studs on the choker and cuffs: not body ----------
metal_boxes = [v['bbox'] for k, v in A['items'].items() if k.startswith(('choker_', 'cuff_'))]
metal = np.zeros((H, W), bool)
for x0, y0, x1, y1 in metal_boxes:
    sl = (slice(y0 - 3, y1 + 4), slice(x0 - 3, x1 + 4))
    metal[sl] |= (L[sl] > 38) & (C[sl] < 16)
metal = cv2.dilate(metal.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
# a spike that sticks out of the band leaves a thin stalk; open the cut region a little
inner2 = inner & ~metal
inner2 = cv2.morphologyEx(inner2.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
# keep the main component(s) only
n, lb, st, _ = cv2.connectedComponentsWithStats(inner2.astype(np.uint8), 8)
big = [i for i in range(1, n) if st[i, 4] > 2000]
inner2 = np.isin(lb, big)
# metal that sits inside the band (studs, domes, the inner parts of spikes) is not a hole in the body: fill holes,
# so only spikes that stick out past the band's edge are cut away
ff = (~inner2).astype(np.uint8)
nb, lbb, stb, _ = cv2.connectedComponentsWithStats(ff, 4)
holes = np.unique(lbb[metal & (lbb != lbb[0, 0])])
inner2 |= np.isin(lbb, holes[holes > 0]) & (stb[lbb, 4] < 5000)

# ---------- labels: dark fabric vs skin / hair, per garment by rows ----------
dark = (L < 33) & (C < 14)
skin = (C >= 12) & (L > 45)
y = np.arange(H)[:, None] * np.ones((1, W))
x = np.ones((H, 1)) * np.arange(W)[None, :]

# boundary pixels of the body and their outward normal
dist_in = cv2.distanceTransform(inner2.astype(np.uint8), cv2.DIST_L2, 5)
bnd = inner2 & (dist_in <= 1.5)
gy, gx = np.gradient(cv2.GaussianBlur(inner2.astype(np.float32), (0, 0), 3))
nrm = np.hypot(gx, gy) + 1e-6
nx, ny = -gx / nrm, -gy / nrm          # outward normal (from inside to outside)

# local material: majority of a band 3..12 px inside the edge, sampled along the inward normal
by, bx = np.nonzero(bnd)
mat = np.zeros(len(by), np.int8)   # 0 skin/other, 1 dark fabric
for i, (yy, xx) in enumerate(zip(by, bx)):
    d = 0; f = 0
    for s in range(3, 13, 2):
        py = int(round(yy - ny[yy, xx] * s)); pxx = int(round(xx - nx[yy, xx] * s))
        if 0 <= py < H and 0 <= pxx < W and inner2[py, pxx]:
            d += 1; f += dark[py, pxx]
    mat[i] = 1 if (d and f / d >= 0.6) else 0

rows = A['rows']
# garment row bands on this art (temp outfit), measured where the label changes along the centre / legs
def first_row(mask_col_rows, start, stop, step=1):
    for yy in range(start, stop, step):
        if mask_col_rows[yy]:
            return yy
    return None

# boot collar: first row (from the knee down) where a leg's edge band stops being jeans-dark and the boot shine starts:
# simpler and robust: the jeans hem / boot collar rows are found by the outline notch; fall back to the art view (2460)
leg_cols = {'R': 860, 'L': 1040}
allow = np.zeros(len(by), np.float32)
zone = np.zeros(len(by), np.int8)  # 1 head, 2 choker, 3 tee shoulder, 4 tee side, 5 sleeve, 6 belt, 7 jeans, 8 boot, 9 cuff, 0 skin
cuff_R = (296, 1140, 470, 1275); cuff_L = (1440, 1150, 1585, 1275)
TEE_HEM = 1075; BELT = (1170, 1262); BOOT_TOP = 2455
for i, (yy, xx) in enumerate(zip(by, bx)):
    inbox = lambda b: b[0] <= xx <= b[2] and b[1] <= yy <= b[3]
    if yy < 494:
        zone[i] = 1; allow[i] = 0
    elif yy < 529 and abs(xx - CX) < 110:
        zone[i] = 2; allow[i] = 4
    elif inbox(cuff_R) or inbox(cuff_L):
        zone[i] = 9; allow[i] = 6 if mat[i] else 0
    elif not mat[i]:
        zone[i] = 0; allow[i] = 0
    elif yy < TEE_HEM + 10:
        # correction after fit 1 (see FIT.md): the shoulder cap above the shoulder joint rows is "tee over the
        # shoulder tops" (3 px) even where its edge turns steep; the sleeve allowance starts below it
        if ny[yy, xx] < -0.7 or yy < 630:
            zone[i] = 3; allow[i] = 3
        elif abs(xx - CX) > 255:
            zone[i] = 5; allow[i] = 9
        else:
            zone[i] = 4; allow[i] = 6
    elif yy < BELT[1]:
        zone[i] = 6; allow[i] = 6
    elif yy < BOOT_TOP:
        zone[i] = 7; allow[i] = 4
    else:
        zone[i] = 8; allow[i] = 10

# propagate allowances inward from each edge pixel: remove p if dist(p) <= allow(nearest edge px)
bmask = np.ones((H, W), np.uint8); bmask[by, bx] = 0
dist_b, lab = cv2.distanceTransformWithLabels(bmask, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
# map label -> boundary index
lab_of_b = lab[by, bx]
amap = np.zeros(lab.max() + 1, np.float32); amap[lab_of_b] = allow
zmap = np.zeros(lab.max() + 1, np.int8); zmap[lab_of_b] = zone
A_near = amap[lab]
Z_near = zmap[lab]
target = inner2 & ~((dist_b < A_near) & (A_near > 0))

# barefoot soles: the welt line (top of the outsole) of each boot = the inner-sole height (L7)
welt = {}
for side, (xa, xb) in {'R': (790, 900), 'L': (1000, 1110)}.items():
    g = rgb[2790:2830, xa:xb].astype(np.float32).mean(2).mean(1)
    welt[side] = int(2790 + np.argmin(g))
sole_bare = float(np.mean(list(welt.values())))
target[int(round(sole_bare)) + 1:] = False

# zones for gating: head (rows only), choker, cuffs, hands beyond the wrist, feet below the ankle are not width-gated
gate = target.copy()
gate[:530] = False
gate[int(rows['ankle']['y']):] = False
# hands: beyond the wrist line (perpendicular to the forearm at the cuff centre)
piv = A['pivots']
for s in ('R', 'L'):
    e = np.array([piv[f'forearm_{s}']['x'], piv[f'forearm_{s}']['y']]); w = np.array([piv[f'hand_{s}']['x'], piv[f'hand_{s}']['y']])
    d = (w - e) / np.linalg.norm(w - e)
    proj = (x - w[0]) * d[0] + (y - w[1]) * d[1]
    side = (x < w[0] + 125) if s == 'R' else (x > w[0] - 125)
    gate &= ~((proj > -40) & side)       # the cuff band (about 40 px either side of its centre) and the hand
cz = np.zeros((H, W), bool); cz[494:530, int(CX - 120):int(CX + 120)] = True
gate &= ~cz

out = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/proxy/target'
save_png((target * 255).astype(np.uint8), out, 'target_mask.png')
save_png((gate * 255).astype(np.uint8), out, 'gate_mask.png')

# per-row runs of the target (every 10 rows) for the record and the fit
runs = {}
for yy in range(150, H, 10):
    r = fr.runs(yy, target, minw=3)
    if r:
        runs[yy] = r
# skin face width at the cheek rows (hair excluded) for the head scale
face = (C > 14) & (L > 55) & inner2
fw = {yy: int(face[yy, int(CX) - 200:int(CX) + 200].sum()) for yy in (380, 400, 420, 440, 460)}

colours = {0: (0, 200, 0), 1: (120, 120, 120), 2: (255, 0, 255), 3: (0, 255, 255), 4: (255, 160, 0), 5: (255, 0, 0),
           6: (255, 255, 0), 7: (0, 120, 255), 8: (160, 80, 255), 9: (255, 100, 180)}
prev = np.zeros((H, W, 3), np.uint8)
prev[inner] = (60, 60, 60); prev[target] = (150, 150, 150); prev[gate & target] = (200, 200, 200)
for z, c in colours.items():
    m = zone == z
    prev[by[m], bx[m]] = c
small = cv2.resize(prev, (W // 3, H // 3), interpolation=cv2.INTER_AREA)
save_png(small, out, 'preview_target_third.png')

info = dict(
    base=FINAL.split('scratchpad/')[1], base_md5=md5(FINAL), frame=[W, H],
    allowances_px=dict(skin=0, tee_side=6, tee_shoulder=3, sleeve=9, belt_rows=6, jeans=4, boot=10, choker=4, cuff=6),
    garment_rows=dict(tee_hem_band=TEE_HEM, belt=BELT, boot_top=BOOT_TOP),
    boot_welt_rows=welt, barefoot_sole_row=sole_bare, boot_interior_sole_row=rows['sole_interior']['y'],
    zone_counts={int(z): int((zone == z).sum()) for z in colours},
    area=dict(inner=int(inner.sum()), target=int(target.sum()), gate=int(gate.sum())),
    face_skin_width=fw,
    runs_every_10=runs,
)
save_json(info, out, 'target.json')
print(json.dumps({k: v for k, v in info.items() if k != 'runs_every_10'}, indent=1))
