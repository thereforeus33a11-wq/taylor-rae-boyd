"""Remove the back view's long-shirt red hem that peeks out under the hair, refilling it with lower-back skin.

python fix_back_hem2.py orig.png base.png dst.png
orig = untouched back__0 (source of the hem/hair pixels), base = image to patch (keeps its other fixes).
The front shows a cropped tee ending under the bust (y ~620), so from behind the shirt hem is hidden
under the hair; whatever of the hem shows between the hair tips (rows ~822-872) becomes skin.
"""
import sys
import cv2, numpy as np
from PIL import Image

o_p, b_p, d_p = sys.argv[1:4]
o = np.asarray(Image.open(o_p).convert('RGB')).astype(np.float32)
out = np.asarray(Image.open(b_p).convert('RGB')).astype(np.float32).copy()
X0, X1, Y0, Y1 = 670, 1000, 640, 874          # hem band and the strip just above it
cls = out.copy(); cls[822:] = o[822:]
R, G, B = cls[..., 0], cls[..., 1], cls[..., 2]
Y = 0.3 * R + 0.59 * G + 0.11 * B
gr, br = G / np.maximum(R, 1), B / np.maximum(R, 1)
hair = (gr > 0.76) & (br < 0.84) & (R > 150)
bg = (np.abs(R - G) < 10) & (np.abs(G - B) < 12) & (Y > 165)
dark = Y < 105
skin = (R - B > 40) & (Y > 90) & (Y < 215) & (gr < 0.76)
near_hair = cv2.dilate(hair.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
near_bg = cv2.dilate(bg.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
near_hair1 = cv2.dilate(hair.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
vert = np.zeros_like(dark)                       # dark pixel that continues up and down (an outline, not the hem's edge)
up = np.zeros_like(dark); dn = np.zeros_like(dark)
for k in range(-5, 6):
    up[4:, :] |= np.roll(dark, k, 1)[:-4, :]; dn[:-4, :] |= np.roll(dark, k, 1)[4:, :]
vert = up & dn
hemrows = np.zeros_like(dark); hemrows[822:837] = True; hemrows[860:874] = True
keep_dark = dark & np.where(hemrows, (near_hair | near_bg) & vert, near_hair | near_bg)
keep = hair | bg | keep_dark
box = np.zeros(Y.shape, bool); box[Y0:Y1, X0:X1] = True
cand = ((R - B > 35) & (gr < 0.76)) | (dark & hemrows)   # skin, red hem, maroon, pink smudges, hem ink
fill = box & ~keep & cand

# source colour per column: clean skin right below the hem
src = np.zeros((X1 - X0, 3), np.float32); ok = np.zeros(X1 - X0, bool)
for j, x in enumerate(range(X0, X1)):
    for y in range(Y1 - 4, Y1 + 40):
        if skin[y:y + 4, x].all():
            src[j] = np.median(o[y + 1:y + 6, x], 0); ok[j] = True; break
idx = np.arange(X1 - X0)
for c in range(3):
    src[:, c] = np.interp(idx, idx[ok], src[ok, c])
src = cv2.medianBlur(src[None].astype(np.uint8), 5)[0].astype(np.float32)
# the skin under the hair tips sits in the hair's cast shadow: one shade tone, as in the original under the hem
rows = o[876:892, 700:960].reshape(-1, 3); rows = rows[skin[876:892, 700:960].reshape(-1)]
shade = np.median(rows, 0)          # the base tan of the lower back
print('shade', shade.astype(int))
colimg = np.zeros_like(o); colimg[:, X0:X1] = shade
out[fill] = colimg[fill]
# soften the seam with the untouched skin below (2 px)
seam = np.zeros_like(fill); seam[Y1 - 1:Y1 + 2, X0:X1] = True
seam &= ~keep
blur = cv2.GaussianBlur(out, (0, 0), 1.0)
out[seam] = blur[seam]
print('filled', int(fill.sum()), 'cols without source', int((~ok).sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(d_p)
