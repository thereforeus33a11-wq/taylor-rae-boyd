# Put his right vampire bite (image-left stud) back into plates/smug.png.
# The stud pixels are copied from plates/smile.png, whose image-left lip corner and lower lip sit in nearly the same
# place (smile corner ~(88,232), smug ~(90,234); smug's lower lip is ~1-2 px higher), moved by (dx, dy) so the pair
# mirrors his left stud like in smile/shy/annoyed and the stud sits ~9 px under the lower lip edge like every other plate.
# Only RGB inside a 6.2 px disc changes; alpha there is already 255. Skin tone of the copied ring is matched to smug.
# usage: python3 -I fix_smug.py <rig_dir_in> <out_png> [dx dy]
import sys
import numpy as np
from PIL import Image

rig, out = sys.argv[1], sys.argv[2]
dx, dy = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (2, -1)
SRC_C = (102.4, 248.0)                      # smile's image-left stud centroid (plate px)
R_IN, R_OUT = 4.6, 6.2                      # stud + pale halo, then feather

src = np.array(Image.open(f'{rig}/plates/smile.png').convert('RGBA')).astype(np.float32)
im = Image.open(f'{rig}/plates/smug.png')
assert im.mode == 'RGBA' and im.size == (256, 288)
tgt = np.array(im).astype(np.float32)
H, W = tgt.shape[:2]
yy, xx = np.mgrid[0:H, 0:W]

d_src = np.hypot(xx - SRC_C[0], yy - SRC_C[1])
tc = (SRC_C[0] + dx, SRC_C[1] + dy)
d_tgt = np.hypot(xx - tc[0], yy - tc[1])

# skin tone match (median of a clean ring around each stud)
ring_s = (d_src >= 6.5) & (d_src <= 9)
ring_t = (d_tgt >= 6.5) & (d_tgt <= 9)
delta = np.median(tgt[ring_t][:, :3], 0) - np.median(src[ring_s][:, :3], 0)

# source shifted onto the target grid
shifted = np.roll(np.roll(src, dy, axis=0), dx, axis=1)
w = np.clip((R_OUT - d_tgt) / (R_OUT - R_IN), 0, 1)[..., None]
assert tgt[d_tgt <= R_OUT + 1][:, 3].min() == 255, 'smug is not opaque at the stud'
new = tgt.copy()
new[..., :3] = w * (shifted[..., :3] + delta) + (1 - w) * tgt[..., :3]
new = np.clip(np.round(new), 0, 255).astype(np.uint8)
changed = np.argwhere((new != np.array(im)).any(-1))
Image.fromarray(new, 'RGBA').save(out, optimize=True)
print(f'stud at {tc}, skin delta {np.round(delta, 1)}, changed px {len(changed)}, bbox x{changed[:,1].min()}-{changed[:,1].max()} y{changed[:,0].min()}-{changed[:,0].max()}')
