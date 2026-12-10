"""feet_dehalo.py: clears the grey band the image edit left outside the outline of his bare feet.

A pixel of skin_feet_<side> is cleared (alpha 0) when it is grey (max-min of RGB < 14, mean 120-198, his skin and
outline are both saturated) and it joins the transparent outside of the layer through other grey pixels (8-neighbour),
so grey inside the foot (none at present) stays. Then the pale pixels (max-min < 14, mean 198 or more) that join the
outside the same way are cleared too, except those touching a saturated pixel of the foot (8-neighbour): that is the
light 1 px rim his outlines carry; the rest is the outer edge of the grey band.
The layer before the change is kept as skin_feet_<side>_v1.png next to it.
usage: python3 feet_dehalo.py --side R|L"""
import argparse, json, os, shutil
import numpy as np, cv2
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('--side', required=True, choices=['R', 'L']); a = ap.parse_args()
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'under', 'feet_' + a.side)
f = os.path.join(d, 'skin_feet_%s.png' % a.side); f1 = os.path.join(d, 'skin_feet_%s_v1.png' % a.side)
if not os.path.exists(f1):
    shutil.copyfile(f, f1)
P = np.asarray(Image.open(f1).convert('RGBA')).copy()
rgb = P[..., :3].astype(np.float64); al = P[..., 3]
sat = rgb.max(2) - rgb.min(2); lum = rgb.mean(2)
grey = (al > 0) & (sat < 14) & (lum > 120) & (lum < 198)
outside = al == 0
n, lab = cv2.connectedComponents((grey | outside).astype(np.uint8), connectivity=8)
keep = np.unique(lab[outside]); keep = keep[keep > 0]
halo = grey & np.isin(lab, keep)
P[halo] = 0; al = P[..., 3]
pale = (al > 0) & (sat < 14) & (lum >= 198)
body = (al > 0) & (sat >= 14)
touch = cv2.dilate(body.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
outside = al == 0
n, lab = cv2.connectedComponents((pale | outside).astype(np.uint8), connectivity=8)
keep = np.unique(lab[outside]); keep = keep[keep > 0]
pale_out = pale & np.isin(lab, keep) & ~touch
P[pale_out] = 0
Image.fromarray(P).save(f)
rep = dict(grey_px=int(grey.sum()), cleared_px=int(halo.sum()), kept_grey_px=int((grey & ~halo).sum()),
           pale_px=int(pale.sum()), pale_cleared_px=int(pale_out.sum()))
json.dump(rep, open(os.path.join(d, 'dehalo.json'), 'w'), indent=1); print(a.side, rep)
