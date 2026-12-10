"""nails_build.py: his bare nails under the black polish (skin_tips_R/_L, z 8/9, drawn only with the polish off).

Same nail shapes as the polish layer (nails_R/_L). Each nail (a polish component of 12+ px: alpha 200+ and luma under
200) is redrawn in his colours: its edge pixels (4-neighbour of a non-nail pixel) in his maroon line colour (median of
his own dark outline pixels on the fingers in the box), the rest as a pale pink nail plate (his fingertip skin mixed with
white: the thumb nail 45 % white, the free edges seen past the fingertips 65 %), with a small near-white highlight on
the thumb nail (its top inner row over the middle half of its length). Every other pixel of the polish layer (its soft
edge and shadow, and faint pixels of the split around the hand) is kept as it is, so the rest of the picture does not
change.
usage: python3 nails_build.py --side R --out ../under/nails"""
import argparse, json, os
import numpy as np, cv2
from PIL import Image
import ulib

ap = argparse.ArgumentParser()
ap.add_argument('--side', required=True, choices=['R', 'L'])
ap.add_argument('--out', required=True)
ap.add_argument('--plate_white', type=float, default=0.45)
ap.add_argument('--tip_white', type=float, default=0.65)
a = ap.parse_args()
BOX = {'R': (216, 1136, 340, 1296), 'L': (1333, 1136, 1456, 1296)}[a.side]
Z = {'R': 8, 'L': 9}[a.side]
x0, y0, x1, y1 = BOX
L = ulib.Layers()
nm = 'nails_' + a.side
N = L.rgba(nm)
U = L.rgba('skin_upper')
n = N[y0:y1, x0:x1].astype(np.float64)
u = U[y0:y1, x0:x1].astype(np.float64)
lum = n[..., :3].mean(2)
pol = (n[..., 3] >= 200) & (lum < 200)
cnt, lab, st, cen = cv2.connectedComponentsWithStats(pol.astype(np.uint8), connectivity=8)
R = np.zeros_like(pol); thumb = np.zeros_like(pol)
for k in range(1, cnt):
    if st[k, cv2.CC_STAT_AREA] < 12:
        continue
    R |= lab == k
    if cen[k][1] + y0 < 1160:
        thumb |= lab == k
pad = np.pad(R, 1)
B = R & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
I = R & ~B
top_in = I & np.pad(B, ((1, 0), (0, 0)))[:-1]
shine = np.zeros_like(I)
if thumb.any():
    tx = np.nonzero(thumb.any(0))[0]
    span = (np.arange(I.shape[1]) >= tx.min() + 0.25 * (tx.max() - tx.min())) & (np.arange(I.shape[1]) <= tx.min() + 0.75 * (tx.max() - tx.min()))
    shine = top_in & thumb & span[None, :]
# his colours
near = cv2.dilate(R.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))) > 0
ul = u[..., :3].mean(2)
line_px = near & (u[..., 3] == 255) & (ul < 90) & (u[..., 0] > u[..., 2] + 8)
skin_px = near & (u[..., 3] == 255) & (ul > 150) & (ul < 235)
C_line = np.median(u[line_px][:, :3], 0)
C_skin = np.median(u[skin_px][:, :3], 0)
white = np.array([255.0, 246.0, 244.0])
C_plate = C_skin * (1 - a.plate_white) + white * a.plate_white
C_tip = C_skin * (1 - a.tip_white) + white * a.tip_white
C_shine = C_skin * 0.15 + white * 0.85
T = n.copy()
T[I & thumb] = np.r_[C_plate, 255]
T[I & ~thumb] = np.r_[C_tip, 255]
T[shine] = np.r_[C_shine, 255]
T[B, :3] = C_line; T[B, 3] = 255
out = np.zeros((L.H, L.W, 4), np.uint8)
out[y0:y1, x0:x1] = np.clip(np.round(T), 0, 255).astype(np.uint8)
od = os.path.join(a.out, a.side)
os.makedirs(od, exist_ok=True)
rep = dict(box=BOX, nails=int(sum(1 for k in range(1, cnt) if st[k, cv2.CC_STAT_AREA] >= 12)), nail_px=int(R.sum()),
           line_px=int(B.sum()), plate_px=int((I & ~shine).sum()), shine_px=int(shine.sum()),
           colours=dict(line=[round(float(v)) for v in C_line], skin=[round(float(v)) for v in C_skin],
                        plate=[round(float(v)) for v in C_plate], tip=[round(float(v)) for v in C_tip]))
rep['md5'] = ulib.save_rgba(os.path.join(od, 'skin_tips_%s.png' % a.side), out)
names = [x for x in L.built() if x != nm]
c_off, _ = ulib.composite(L, names, extra={'skin_tips_' + a.side: (Z, out)}, box=BOX)
c_on, _ = ulib.composite(L, L.built(), box=BOX)
np.save(os.path.join(od, 'off_crop.npy'), c_off)
d = np.abs(c_off - c_on).max(2)
rep['changed_outside_nails_px'] = int(((d > 1) & ~(cv2.dilate(R.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)).sum())
S = 5
ims = [ulib.up(c_on, S), ulib.up(c_off, S)]
w_, h_ = ims[0].size
sh = Image.new('RGB', (2 * w_ + 8, h_), (40, 40, 40))
sh.paste(ims[0], (0, 0)); sh.paste(ims[1], (w_ + 8, 0))
sh.save(os.path.join(od, 'compare_5x.png'))
json.dump(rep, open(os.path.join(od, 'build.json'), 'w'), indent=1)
print(json.dumps(rep))
