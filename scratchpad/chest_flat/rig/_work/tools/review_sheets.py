"""Regenerate rig_him/body/review mask sheets for the flat-chest plate.
python3 -I review_sheets.py <scratchpad>
The original sheets were made ad hoc (no script). Recipe fitted from them: full-res overlay, k=0.55 per mask layer,
crop, LANCZOS scale. To keep every unchanged pixel byte-exact, new = old + (approx(new) - approx(old))."""
import sys
import numpy as np
from PIL import Image
S = sys.argv[1]
RH, NEW = f'{S}/rig_him/body', f'{S}/chest_flat/rig'
MN = f'{S}/chest_flat/rig/_work/masks_new/masks'
Bo = np.asarray(Image.open(f'{RH}/body.png').convert('RGB')).astype(np.float32)
Bn = np.asarray(Image.open(f'{NEW}/body/body.png').convert('RGB')).astype(np.float32)
def L(d, n): return np.asarray(Image.open(f'{d}/{n}')).astype(np.float32) / 255
def render(B, layers, box, sc, k=0.55):
    o = B.copy()
    for m, c in layers:
        o = o * (1 - k * m[..., None]) + np.float32(c) * k * m[..., None]
    x0, y0, x1, y1 = box
    im = Image.fromarray(np.clip(np.round(o[y0:y1, x0:x1]), 0, 255).astype(np.uint8))
    if sc != 1:
        im = im.resize((round((x1 - x0) * sc), round((y1 - y0) * sc)), Image.LANCZOS)
    return np.asarray(im).astype(np.float32)
spec = {
    'masks_skin.png': ([('skin.png', (0, 255, 255))], (0, 0, 1664, 2496), 0.4),
    'masks_column.png': ([('head.png', (255, 60, 60)), ('neck.png', (60, 255, 60)), ('chest.png', (60, 120, 255))],
                         (520, 40, 1160, 960), 0.75),
    'masks_hair.png': ([('hair_white.png', (0, 255, 0)), ('hair_black.png', (0, 0, 255)), ('hair_crimson.png', (255, 255, 0))],
                       (570, 50, 1110, 650), 1.0),
}
for name, (lay, box, sc) in spec.items():
    old = np.asarray(Image.open(f'{RH}/review/{name}').convert('RGB')).astype(np.float32)
    ro = render(Bo, [(L(f'{RH}/masks', n), c) for n, c in lay], box, sc)
    rn = render(Bn, [(L(MN, n), c) for n, c in lay], box, sc)
    h, w = old.shape[:2]
    delta = np.zeros_like(old); delta[:min(h, ro.shape[0]), :min(w, ro.shape[1])] = (rn - ro)[:h, :w]
    new = np.clip(np.round(old + delta), 0, 255).astype(np.uint8)
    Image.fromarray(new).save(f'{NEW}/body/review/{name}')
    ch = np.abs(delta).max(2) > 0.5
    ys, xs = np.nonzero(ch)
    print(name, 'recipe err vs old sheet %.3f' % np.abs(ro[25:h, :w] - old[25:h, :w]).mean(), 'changed px', int(ch.sum()),
          'box', (xs.min(), ys.min(), xs.max(), ys.max()) if ch.any() else None)
Image.open(f'{NEW}/body/body.png').convert('RGB').resize((555, 832), Image.LANCZOS).save(f'{NEW}/body/review/body_small.png')
print('body_small ok')
