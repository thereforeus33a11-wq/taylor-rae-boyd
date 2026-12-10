"""s8_mask.py KIND SRC - widen the v16 allowed mask ONLY for the hair outline/silhouette at the lower sides.

Adds pixels outside the allowed mask where the C head (SRC) and v14 differ AND the difference belongs to the hair
silhouette: r1's wider lower-left hair, v14's hair-tip wedge over the left collar trim, and v14's hair-bottom
fragment at the lower right. Neck/collar-bone differences are NOT added (they stay v14).
Writes C/mask_widened_KIND.png."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl
kind = sys.argv[1]
src = sys.argv[2]
v14 = np.asarray(Image.open(cl.V14[kind]).convert('RGB')).astype(int)
img = np.asarray(Image.open(src).convert('RGB')).astype(int)
m = np.asarray(Image.open(os.path.join(cl.F17, 'prep', 'allowed_mask_v16.png')).convert('L')) > 127
d = np.abs(img - v14).max(-1)
# hair-outline boxes (x0, y0, x1, y1): lower-left silhouette + collar wedge, lower-right hair bottom
BOXES = [(585, 380, 672, 470), (968, 430, 1022, 450)]
box = np.zeros_like(m)
for x0, y0, x1, y1 in BOXES:
    box[y0:y1, x0:x1] = True
seed = (d > 12) & ~m & box
weak = (d > 3) & ~m & box
lab, n = ndi.label(weak, np.ones((3, 3)))
ids = np.setdiff1d(np.unique(lab[seed]), [0])
keep = np.isin(lab, ids) if n else np.zeros_like(m)
add = ndi.binary_dilation(keep, np.ones((3, 3))) & box & ~m
# fill tiny holes so the added region is solid
add = ndi.binary_fill_holes(add | m) & ~m & box
wm = m | add
Image.fromarray((wm * 255).astype(np.uint8)).save(os.path.join(cl.F17, 'C', 'mask_widened_%s.png' % kind))
print(kind, 'added', int(add.sum()), 'px; remaining d>12 outside widened:', int(((d > 12) & ~wm).sum()))
