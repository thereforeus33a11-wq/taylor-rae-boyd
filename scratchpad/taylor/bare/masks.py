"""Clothing masks from a clothed view.
python masks.py view.png outprefix  -> outprefix_{visor,shirt,gloves,shorts,flipflops}.png (0/255) + outprefix_ov.png
Each mask = the item's colour region (closed, holes filled) + the ink outline touching it."""
import sys
import numpy as np, cv2
from PIL import Image
src, pre = sys.argv[1:3]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W = a.shape[:2]
R, G, B = a[..., 0], a[..., 1], a[..., 2]
Y = 0.3 * R + 0.59 * G + 0.11 * B
mx, mn = a.max(2), a.min(2)
bgc = np.median(a[5:40, 5:40].reshape(-1, 3), 0)
fg = np.abs(a - bgc).sum(2) > 45
rows = fg.sum(1)
top = int(np.where(rows > 150)[0][0]); sole = int(np.where(rows > 0)[0][-1]); h = sole - top
fy = (np.arange(H)[:, None] - top) / h + np.zeros((1, W))
isbg = np.abs(a - bgc).sum(2) < 14
ink = Y < 100
red = (R > 90) & (G < 0.5 * R) & (B < 0.62 * R) & (R - G > 55)
white = (mx - mn < 42) & (Y > 150) & ~isbg & (R - B < 14)
denim = (B > R + 12) & (B >= G) & (Y > 55) & (Y < 172)
lining = (B > R + 6) & (Y > 165) & ~isbg
plum = (R - G > 18) & (B - G > 6) & (Y < 95) & (R < 140) & ~ink | ((R - G > 18) & (B - G > 6) & (Y < 95))


def comps(m, min_area, open_k=3):
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((open_k, open_k), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= min_area
    return keep[lab]


def fill(m, close_k):
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_k, close_k)))
    ff = m.copy(); mm = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, mm, (0, 0), 1)
    return (m > 0) | (ff == 0)


def with_ink(m, r=4):
    near = cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) > 0
    return m | (ink & near)


out = {}
z = lambda lo, hi: (fy >= lo) & (fy < hi)
out['visor'] = with_ink(fill(comps(red & z(-0.05, 0.12), 400), 7))
gr_, br_ = G / np.maximum(R, 1), B / np.maximum(R, 1)
hairish = (gr_ > 0.8) & (br_ < 0.88) & (R > 160) & (R - B > 22)
wcore = comps(white & z(0.10, 0.27), 1500, 7)
_n, _lab = cv2.connectedComponents(wcore.astype(np.uint8), connectivity=8)
_rd = cv2.dilate((red & z(0.10, 0.27)).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
_ok = np.zeros(_n, bool); _ok[np.unique(_lab[_rd & wcore])] = True; _ok[0] = False
wcore = _ok[_lab]                                  # white parts touching the red trim = shirt (not hair halos)
# whole red trim / logo components that touch the white shirt
_rz = (red & z(0.10, 0.28)).astype(np.uint8)
_n2, _lab2 = cv2.connectedComponents(_rz, connectivity=8)
_wd = cv2.dilate(wcore.astype(np.uint8), np.ones((11, 11), np.uint8)) > 0
_ok2 = np.zeros(_n2, bool); _ok2[np.unique(_lab2[_wd & (_rz > 0)])] = True; _ok2[0] = False
rnear = _ok2[_lab2]
sh0 = fill(wcore | rnear, 11) & ~hairish
# grow back thin white/red bits (gaps between logo letters, trim edges) next to the shirt
grow = (white | red) & (cv2.dilate(sh0.astype(np.uint8), np.ones((21, 21), np.uint8)) > 0) & z(0.10, 0.28) & ~hairish
sh = comps(fill(sh0 | grow, 7) & ~hairish, 1500, 3)
out['shirt'] = with_ink(sh)
out['gloves'] = with_ink(fill(comps(red & z(0.34, 0.52), 800), 9))
dn = comps(denim & z(0.34, 0.52), 1500)
dn_near = cv2.dilate(dn.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
dn = dn | comps(lining & dn_near & z(0.34, 0.52), 60, 1)
# pocket linings, cuff bits and belt loops: thick cloth-coloured blobs inside the figure (not the background,
# not the thin blue rim light along the contours)
nearbg = (np.abs(a - bgc).sum(2) < 40).astype(np.uint8)
_nb, _lb = cv2.connectedComponents(nearbg, connectivity=4)
_border = np.unique(np.r_[_lb[0], _lb[-1], _lb[:, 0], _lb[:, -1]])
outside = np.isin(_lb, _border[_border > 0]) & (nearbg > 0)
clothy = (B >= R - 8) & (Y > 60) & ~outside & ~hairish & z(0.34, 0.54)
thick = cv2.morphologyEx(clothy.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0
thick = (cv2.dilate(thick.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0) & clothy
print('extra lining/loop px', int((thick & ~dn).sum()))
out['shorts'] = with_ink(fill(dn | thick, 9))
out['flipflops'] = with_ink(fill(comps(plum & z(0.90, 1.01), 300), 7), 3)
ov = a.copy()
cols = {'visor': (255, 0, 0), 'shirt': (0, 200, 0), 'gloves': (255, 0, 255), 'shorts': (0, 120, 255), 'flipflops': (255, 160, 0)}
for k, m in out.items():
    Image.fromarray((m * 255).astype(np.uint8)).save(f'{pre}_{k}.png')
    ov[m] = ov[m] * 0.45 + np.array(cols[k]) * 0.55
    print(k, int(m.sum()))
Image.fromarray(np.clip(ov, 0, 255).astype(np.uint8)).save(f'{pre}_ov.png')
print('top', top, 'sole', sole)
