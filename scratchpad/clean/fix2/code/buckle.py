"""Fix round 2, buckle: rebuild the buckle window with method F's own generic path (Lanczos low band + Venice
high band on the art's edges, local-range clamp), WITHOUT the frame/prong geometry. The art's buckle is an open
C-shaped frame whose right side runs under the belt; the F frame item was a closed rounded rectangle, which pasted
a rectangle edge (seams at 1x x=975 and 986), a flat highlight block and a doubled top edge into the top bar.
Output: work/buckle_patch_2x.png (2x of the 1x box BOX) and work/buckle_mask_2x.png."""
import sys, time
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix2/code')
from common import *
sys.path.insert(0, CL + '/master_work/code')
import run_F as F
from c_outline import full_masks
F.ITEMS = [it for it in F.ITEMS if not (it['name'].startswith('buckle') or it['name'].startswith('navel'))]
fin = rd(FIN.format('E2_MB')); bg, core = full_masks(fin)
BOX = (880, 1160, 1010, 1280)          # pasted region (1x)
W0 = (BOX[0] - 40, BOX[1] - 40, BOX[2] + 40, BOX[3] + 40)
t = time.time()
o, _ = F.build(fin, *W0, bg, core)
print('built', round(time.time() - t, 1), 's')
cx0, cy0 = 2 * (BOX[0] - W0[0]), 2 * (BOX[1] - W0[1])
patch = o[cy0:cy0 + 2 * (BOX[3] - BOX[1]), cx0:cx0 + 2 * (BOX[2] - BOX[0])]
wr(FX + '/work/buckle_patch_2x.png', patch)
# paste mask: the old frame/prong influence zone (geometry + halo + metal_keep), feathered
from c_metal2 import item_alpha
H, W = patch.shape[:2]
fr = [it for it in __import__('run_C').CFG['c4_belt_navel_hem']['items'] if it['name'].startswith('buckle')]
a = np.zeros((H, W), np.float32)
for it in fr: a = np.maximum(a, item_alpha(it, H, W, BOX[0], BOX[1]))
z = ndi.binary_dilation(a > 0.01, iterations=14)
mk = np.clip(cv2.GaussianBlur(z.astype(np.float32), (0, 0), 3.0) * 1.3, 0, 1)
cv2.imwrite(FX + '/work/buckle_mask_2x.png', np.round(mk * 255).astype(np.uint8))
m2 = rd(M2.format('E2_MB'))
old = m2[2 * BOX[1]:2 * BOX[3], 2 * BOX[0]:2 * BOX[2]]
print('max diff outside mask', np.abs(old - patch)[mk < 0.01].max(), 'p99', np.percentile(np.abs(old - patch)[mk < 0.01], 99))
