"""Lighten the khaki hair-shadow tone toward the OG / v14 grey-beige (shared by clothed and bare).
The reviewers measured the shadowed hair beside the neck at about (169,134,104): warmer and darker than the OG near-front
panel (182-198, 151-172, 119-145) and v14 (185,153,123). The same khaki cel tone is used all over the new head (about
175,144,114), so a box-limited fix would leave hard seams. Every khaki hair-shadow pixel in the head (x 560-1040, y 0-448;
colour within ~30 of the khaki cluster, soft weight, skin and the red visor excluded) is multiplied per channel by
K = (184,152,122) / (170,136,107): the neck-side shadow goes to about (184,152,122), the other khaki to about (190,162,131),
all inside the OG range; strand lines inside keep their relative darkness."""
import numpy as np, cv2
from scipy import ndimage as ndi

K = np.array([184., 152., 122.]) / np.array([170., 136., 107.])
REF = np.array([173., 141., 111.])

def apply(a, box=(560, 0, 1040, 449)):
    a = a.astype(np.float32); out = a.copy()
    H, W = a.shape[:2]
    x0, y0, x1, y1 = box
    inb = np.zeros((H, W), bool); inb[y0:y1, x0:x1] = True
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    gr = G / np.maximum(R, 1)
    dist = np.linalg.norm(a - REF, axis=2)
    w = np.clip(1 - (dist - 22) / 12, 0, 1)
    hairish = (gr > 0.72) & (gr < 0.90) & (R - B > 35)
    w = w * hairish * inb
    # strand lines inside khaki regions: dark pixels surrounded by khaki get the same gain
    kh = w > 0.5
    reg = ndi.binary_closing(kh, np.ones((5, 5))) & inb
    dark_in = reg & ~kh & (R - B > 8) & (a @ np.array([0.299, 0.587, 0.114]) < 160)
    w = np.maximum(w, dark_in * 1.0)
    out = a * (1 - w[..., None]) + np.clip(a * K, 0, 255) * w[..., None]
    side = np.zeros((H, W), bool)
    side[380:446, 688:752] = True; side[380:446, 848:906] = True
    m = side & (w > 0.9) & (dist < 20)
    return np.clip(out, 0, 255), dict(neckside_before=np.median(a[m], 0).round(1), neckside_after=np.median(out[m], 0).round(1),
                                      px=int((w > 0).sum()))
