import sys, os, json, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
N = np.array(Image.open(os.path.join(HERE, 'cand_A3.png')).convert('RGB')).astype(np.float32)
dA = np.abs(N - A).max(2) > 0; dT = np.abs(N - T).max(2) > 0
r = {}
r['eye_boxes_changed_vs_T5'] = int(dT[EYES].sum())
r['metal_changed_vs_T5'] = int(dT[metal].sum())
r['objects_changed_vs_T5(tee,jeans,belt,cuffs,nails,choker)'] = int(dT[objects].sum())
r['outline_changed_vs_T5'] = int(dT[outline].sum())
bg = (gray < 40) & ~(cv2.dilate(BODY.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0) & ~FACE
r['background_changed_vs_T5'] = int(dT[bg].sum())
r['T5_near_black_changed'] = int(dT[T.max(2) < 30].sum())
r['below_y1470_changed_vs_T5'] = int(dT[1470:].sum())
r['chest_tee_box_changed_vs_T5'] = int(dT[620:1000, 760:1180].sum())
core_tat = tattoo & (tolab(A)[..., 0] < 50)
r['tattoo_ink_core_changed_vs_A'] = int(dA[core_tat].sum())
r['px_changed_vs_A'] = int(dA.sum())
mcore = box(912, 1058, 982, 1150) & (((R - B) < 22) | (gray < 175))
mcore = cv2.erode(mcore.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
r['navel_metal_core_changed_vs_A'] = int(dA[mcore].sum())
for n, m in (('face', box(830, 230, 1100, 497)), ('neck', NECK), ('arm_L', ARM_L), ('arm_R', ARM_R), ('hands', HAND_L | HAND_R), ('belly', BELLY)):
    r['changed_vs_A_' + n] = int((dA & m).sum())
def width(img, y):
    g = img[y].mean(1); s = (g > 45)
    xs = np.nonzero(s)[0]; return int(xs.max() - xs.min()) if len(xs) else 0
r['silhouette_px_flipped_vs_A(mean>25)'] = int(((N.mean(2) > 25) != (A.mean(2) > 25)).sum())
r['metal_changed_vs_A'] = int(dA[metal].sum())
r['outline_changed_vs_A'] = int(dA[outline].sum())
# depth: belly L profile across y 1120 (centre vs flanks), A vs A3
la, ln = tolab(A), tolab(N)
for nm, (x0, x1) in (('flankL', (740, 790)), ('centre', (860, 900)), ('flankR', (1110, 1160))):
    m = BELLY[1100:1140, x0:x1] & (skin[1100:1140, x0:x1])
    r['belly_L_%s_A' % nm] = round(float(la[1100:1140, x0:x1, 0][m].mean()), 2)
    r['belly_L_%s_A3' % nm] = round(float(ln[1100:1140, x0:x1, 0][m].mean()), 2)
bm = BELLY & skin.astype(bool) & ~metal
r['belly_L_std_A'] = round(float(la[..., 0][bm].std()), 2); r['belly_L_std_A3'] = round(float(ln[..., 0][bm].std()), 2)
r['belly_L_std_T5'] = round(float(tolab(T)[..., 0][bm].std()), 2)
# coolness check: skin pixels cooler (b*) than T5 by > 1
lt = tolab(T); sk = BODY & skin.astype(bool) & (lt[..., 0] > 60)
r['body_px_cooler_than_T5_by_gt2_b'] = int((sk & (ln[..., 2] < lt[..., 2] - 2)).sum())
r['body_px_cooler_than_T5_by_gt2_b_in_A'] = int((sk & (la[..., 2] < lt[..., 2] - 2)).sum())
json.dump(r, open(os.path.join(HERE, 'work', 'measure_skin3.json'), 'w'), indent=1)
for k, v in r.items(): print(k, v)
