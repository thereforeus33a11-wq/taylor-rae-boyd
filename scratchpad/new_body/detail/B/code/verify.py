import numpy as np, cv2, json
from PIL import Image
import scipy.ndimage as nd
from skimage.morphology import skeletonize
T = np.array(Image.open('../../tall5/T5.png').convert('RGB')).astype(np.float32)
C = np.array(Image.open('../cand_B.png').convert('RGB')).astype(np.float32)
m = np.load('work/masks.npz')
H, W = T.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
res = {}
d = np.abs(T - C).mean(-1)
# face / head
head = (yy < 541)
painted = cv2.dilate((m['paintF'] > 0.002).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
res['head_mean_absdiff_away_from_freckles_flush'] = round(float(d[head & ~painted].mean()), 4)
res['head_px_changed_away_from_freckles_flush'] = int((d[head & ~painted] > 0).sum())
res['head_mean_absdiff_all'] = round(float(d[head].mean()), 4)
res['painted_face_px'] = int((m['paintF'] > 0.002).sum())
eyes = m['eyes']
res['eye_regions_max_absdiff'] = float(np.abs(T - C)[eyes].max())
# outside the body skin
body_zone = cv2.dilate(m['Ms'].astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
res['mean_absdiff_outside_body_skin_and_head'] = round(float(d[~body_zone & ~head].mean()), 4)
res['px_changed_outside_body_skin_and_head'] = int((d[~body_zone & ~head] > 0).sum())
res['mean_absdiff_on_body_skin'] = round(float(d[m['Ms']].mean()), 2)
# proportions: figure (non-background) widths
def fig_mask(A):
    return (A.max(-1) > 40)
fT, fC = fig_mask(T), fig_mask(C)
def width(f, y):
    xs = np.where(f[y, 520:1400])[0]
    return int(xs.max() - xs.min() + 1) if len(xs) else 0
rows = {'hip_widest': None, 'thigh_y1600': 1600, 'thigh_y1750': 1750, 'waist_y1110_torso': None}
wsT = [width(fT, y) for y in range(1200, 1500)]
yh = 1200 + int(np.argmax(wsT))
res['hip_row'] = yh
res['hip_width_T5'] = width(fT, yh); res['hip_width_cand'] = width(fC, yh)
for y in (1600, 1750):
    res[f'thigh_width_y{y}_T5'] = width(fT, y); res[f'thigh_width_y{y}_cand'] = width(fC, y)
res['figure_mask_px_diff'] = int((fT != fC).sum())
# heads: landmarks are T5's (skull 159.3, chin 495) and soles; check soles rows identical
soleT = [np.where(fT[:, x])[0].max() for x in range(850, 1050, 10) if fT[:, x].any()]
soleC = [np.where(fC[:, x])[0].max() for x in range(850, 1050, 10) if fC[:, x].any()]
res['lowest_figure_row_T5_vs_cand'] = [int(max(soleT)), int(max(soleC))]
res['head_count'] = round((2844.0 - 159.3) / 335.7, 3)
# line weights: interior/contour lines L<110 that are thin
def line_stats(A, region, thr=110):
    L = A.mean(-1)
    core = (L < thr) & region
    lab, n = nd.label(core)
    dt = nd.distance_transform_edt(core)
    if n == 0: return None
    mx = np.array(nd.maximum(dt, lab, range(1, n + 1)))
    keep = np.zeros(n + 1, bool); keep[1:] = (mx <= 5) & (np.array(nd.sum(core, lab, range(1, n + 1))) > 25)
    lines = keep[lab]
    sk = skeletonize(lines)
    widths = 2 * dt[sk] - 1
    col = np.median(A[lines & (L < 80)], 0) if (lines & (L < 80)).any() else None
    return {'median_width_px': round(float(np.median(widths)), 2), 'p75_width_px': round(float(np.percentile(widths, 75)), 2),
            'n_skeleton_px': int(sk.sum()), 'median_core_colour': '#%02x%02x%02x' % tuple(int(c) for c in col) if col is not None else None}
face_reg = (xx > 845) & (xx < 1075) & (yy > 380) & (yy < 500) & ~eyes
arm_reg = (((xx > 150) & (xx < 760)) | ((xx > 1180) & (xx < 1800))) & (yy > 640) & (yy < 1460) & cv2.dilate(m['Ms'].astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
res['lines_head_lower_face_T5'] = line_stats(T, face_reg)
res['lines_body_arms_hands_T5'] = line_stats(T, arm_reg)
res['lines_body_arms_hands_cand'] = line_stats(C, arm_reg)
res['lines_halfmax_head_lower_face_T5'] = line_stats(T, face_reg, 140)
res['lines_halfmax_body_T5'] = line_stats(T, arm_reg, 140)
res['lines_halfmax_body_cand'] = line_stats(C, arm_reg, 140)
# neck seam: line width just under the jaw vs just above the choker are both head pixels; check lines on neck below choker
# shadow colour on body skin
def shadow(A):
    sk = m['Ms'] & (A[..., 0] > 150) & (A[..., 0] - A[..., 2] > 12)
    L = A.mean(-1); thr = np.percentile(L[sk], 15)
    s = A[sk & (L < thr)]; return '#%02x%02x%02x' % tuple(int(c) for c in np.median(s, 0))
def base(A):
    sk = m['Ms'] & (A[..., 0] > 150) & (A[..., 0] - A[..., 2] > 12)
    L = A.mean(-1); thr = np.percentile(L[sk], 60)
    s = A[sk & (L > thr)]; return '#%02x%02x%02x' % tuple(int(c) for c in np.median(s, 0))
res['body_skin_base_T5'] = base(T); res['body_skin_base_cand'] = base(C)
res['body_skin_shadow_p15_T5'] = shadow(T); res['body_skin_shadow_p15_cand'] = shadow(C)
print(json.dumps(res, indent=1))
json.dump(res, open('work/verify.json', 'w'), indent=1)
