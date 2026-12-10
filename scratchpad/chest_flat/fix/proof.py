"""Proofs for the S-tick fix (front). Writes fix/proof/*.png and fix/proof/proof.json."""
import numpy as np, hashlib, json, cv2
from PIL import Image
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
CANON = S + '/venice_help/turnaround/final/clothed_front.png'
PREV = S + '/chest_flat/fix/prev_clothed_front.png'
FINAL = S + '/chest_flat/final/clothed_front.png'
PD = S + '/chest_flat/fix/proof/'
ims = {k: Image.open(p) for k, p in [('canon', CANON), ('prev', PREV), ('final', FINAL)]}
A = {k: np.asarray(v.convert('RGB')).astype(int) for k, v in ims.items()}
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()
def box(d):
    ys, xs = np.nonzero(d)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(ys) else None
d_prev = np.abs(A['final'] - A['prev']).max(2)
d_can = np.abs(A['final'] - A['canon']).max(2)
d_prev_can = np.abs(A['prev'] - A['canon']).max(2)
allowed = np.zeros_like(d_prev, bool); allowed[662:687, 886:917] = True
crops = {
    'head_face_hair_all_face_piercings_choker (0,0,1664,600)': (0, 0, 1664, 600),
    'face_head_hair (430,0,1180,600)': (430, 0, 1180, 600),
    'choker+neck (700,500,1000,600)': (700, 500, 1000, 600),
    'left arm+glove (0,600,640,1700)': (0, 600, 640, 1700),
    'right arm+glove (1030,600,1664,1700)': (1030, 600, 1664, 1700),
    'midriff+navel skull+hips+jeans+boots (0,850,1664,2496)': (0, 850, 1664, 2496),
    'navel skull barbell (770,920,930,1030)': (770, 920, 930, 1030),
    'rest of the print, letters left of the S (700,640,880,830)': (700, 640, 880, 830),
    'rest of the print, letters right of the S (920,640,1010,830)': (920, 640, 1010, 830),
}
sha = lambda im, b: hashlib.sha1(im.convert('RGB').crop(b).tobytes()).hexdigest()[:12]
ident = {k: {'canon': sha(ims['canon'], b), 'prev': sha(ims['prev'], b), 'final': sha(ims['final'], b)} for k, b in crops.items()}
for k, v in ident.items():
    v['final_eq_prev'] = v['final'] == v['prev']
    v['final_eq_canon'] = v['final'] == v['canon']
rep = {
    'files': {'canon': CANON, 'prev': PREV, 'final': FINAL},
    'md5': {'canon': md5(CANON), 'prev': md5(PREV), 'final': md5(FINAL)},
    'size_mode': {k: [list(v.size), v.mode] for k, v in ims.items()},
    'fix_vs_prev': {'changed_pixels': int((d_prev > 0).sum()), 'changed_over_8': int((d_prev > 8).sum()),
                     'changed_box_xyxy_inclusive': box(d_prev),
                     'allowed_box_xyxy_inclusive': [886, 662, 916, 686],
                     'any_change_outside_allowed_box': bool((d_prev[~allowed] > 0).any())},
    'final_vs_canon': {'changed_pixels': int((d_can > 0).sum()), 'changed_over_8': int((d_can > 8).sum()),
                       'changed_box_xyxy_inclusive': box(d_can),
                       'round1_box_xyxy_inclusive': box(d_prev_can),
                       'inside_round1_box': bool((d_can[:618].max() == 0) and (d_can[834:].max() == 0) and (d_can[:, :660].max() == 0) and (d_can[:, 1014:].max() == 0))},
    'identical_crops_sha1': ident,
}
json.dump(rep, open(PD + 'proof.json', 'w'), indent=1)
print(json.dumps({k: rep[k] for k in ('md5', 'size_mode', 'fix_vs_prev', 'final_vs_canon')}, indent=1))
print('all crops final==prev:', all(v['final_eq_prev'] for v in ident.values()), ' final==canon:', all(v['final_eq_canon'] for v in ident.values()))
# diff masks
cv2.imwrite(PD + 'diff_mask_fix_vs_prev.png', ((d_prev > 0) * 255).astype(np.uint8))
z = cv2.resize(((d_prev[650:700, 870:930] > 0) * 255).astype(np.uint8), None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST)
z = cv2.cvtColor(z, cv2.COLOR_GRAY2BGR); cv2.rectangle(z, ((886 - 870) * 8, (662 - 650) * 8), ((917 - 870) * 8 - 1, (687 - 650) * 8 - 1), (0, 0, 255), 2)
cv2.imwrite(PD + 'diff_mask_fix_vs_prev_8x_with_allowed_box.png', z)
cv2.imwrite(PD + 'diff_mask_final_vs_canon.png', ((d_can > 0) * 255).astype(np.uint8))
# before/after crops
B = {k: cv2.imread(p) for k, p in [('canon', CANON), ('prev', PREV), ('final', FINAL)]}
def crop(I, b, s, boost=False):
    x0, y0, x1, y1 = b; C = I[y0:y1, x0:x1].astype(np.float32)
    if boost: C = np.clip((C - 10) * 2.0, 0, 255)
    return cv2.resize(C.astype(np.uint8), None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST)
def strip(b, s, boost=False):
    parts = [crop(B[k], b, s, boost) for k in ('canon', 'prev', 'final')]
    sep = np.full((parts[0].shape[0], 6, 3), 255, np.uint8)
    return np.concatenate([parts[0], sep, parts[1], sep, parts[2]], 1)
cv2.imwrite(PD + 'tick_8x_canon_prev_final.png', strip((885, 660, 916, 691), 8))
cv2.imwrite(PD + 'tick_8x_canon_prev_final_boost.png', strip((885, 660, 916, 691), 8, True))
cv2.imwrite(PD + 'print_2x_canon_prev_final.png', strip((760, 600, 1010, 780), 2))
cv2.imwrite(PD + 'chest_1x_canon_prev_final.png', strip((640, 560, 1040, 900), 1))
cv2.imwrite(PD + 'face_canon_vs_final.png', np.concatenate([crop(B['canon'], (600, 150, 1060, 600), 1), np.full((450, 6, 3), 255, np.uint8), crop(B['final'], (600, 150, 1060, 600), 1)], 1))
