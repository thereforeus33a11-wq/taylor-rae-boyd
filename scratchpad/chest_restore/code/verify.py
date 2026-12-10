"""Independent checks of the deliverables (re-reads every file from disk)."""
import json
from common import *
r = {}
E = np.asarray(Image.open(E2MB).convert('RGB')); N = np.asarray(Image.open(CR + 'now_B.png').convert('RGB'))
P = np.asarray(Image.open(CR + 'patch_B.png')); H = np.asarray(Image.open(H32).convert('RGB')); HB = np.asarray(Image.open(CR + 'h32_B.png').convert('RGB'))
tee = np.load(CR + 'work/tee_mask.npy')
r['sizes'] = dict(now_B=list(Image.open(CR + 'now_B.png').size), patch_B=list(Image.open(CR + 'patch_B.png').size), patch_mode=Image.open(CR + 'patch_B.png').mode,
                  h32=list(Image.open(H32).size), h32_B=list(Image.open(CR + 'h32_B.png').size))
A = P[..., 3] > 0
r['now_B_equals_E2MB_outside_patch'] = bool((N[~A] == E[~A]).all())
d = (N != E).any(2)
r['now_B_changed_px'] = int(d.sum()); ys, xs = np.where(d); r['now_B_changed_bbox_xyxy'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
r['changed_px_outside_patch_alpha'] = int((d & ~A).sum())
r['changed_px_outside_tee_mask'] = int((d & ~tee).sum())
r['patch_alpha_px'] = int(A.sum()); ay, ax = np.where(A); r['patch_bbox_xyxy'] = [int(ax.min()), int(ay.min()), int(ax.max()), int(ay.max())]
r['patch_alpha_outside_tee_mask_px'] = int((A & ~tee).sum())
FA = np.zeros(H.shape[:2], bool); FA[208:208 + A.shape[0]] = A
r['h32_B_equals_h32_outside_patch'] = bool((HB[~FA] == H[~FA]).all())
dh = (HB != H).any(2); r['h32_B_changed_px'] = int(dh.sum()); ys, xs = np.where(dh); r['h32_B_changed_bbox_xyxy'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
r['h32_B_chest_equals_now_B_chest'] = bool((HB[208:208 + A.shape[0]][A] == N[A]).all())
r['h32_base_under_patch_equals_E2MB'] = bool((H[208:208 + A.shape[0]][A] == E[A]).all())
# head / face / everything above the tee untouched
r['rows_above_patch_identical'] = bool((N[:int(ay.min())] == E[:int(ay.min())]).all())
r['rows_below_patch_identical'] = bool((N[int(ay.max()) + 1:] == E[int(ay.max()) + 1:]).all())
json.dump(r, open(CR + 'work/verify.json', 'w'), indent=1)
print(json.dumps(r, indent=1))
