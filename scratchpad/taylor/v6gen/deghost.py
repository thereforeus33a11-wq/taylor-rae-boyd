"""Remove faint ghost lines inside a pale band: pale-ish pixels in a box get a smooth colour from the clean pale
pixels around them (normalized convolution). Pixels near tan (the band's own edge) are left alone.
python deghost.py src dst x0 y0 x1 y1 [poly json]"""
import sys, json
import cv2, numpy as np
from PIL import Image, ImageDraw
src, dst = sys.argv[1:3]; x0, y0, x1, y1 = map(int, sys.argv[3:7])
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W = a.shape[:2]
R, G, B = a[..., 0], a[..., 1], a[..., 2]
Y = 0.3 * R + 0.59 * G + 0.11 * B; gr = G / np.maximum(R, 1)
box = np.zeros((H, W), bool); box[y0:y1, x0:x1] = True
if len(sys.argv) > 7:
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([tuple(p) for p in json.loads(sys.argv[7])], fill=1)
    box &= np.asarray(m).astype(bool)
skin = (R - B > 30) & (Y > 120)
tan = skin & (gr < 0.715)
neartan = cv2.dilate(tan.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
ink = Y < 100
nearink = cv2.dilate(ink.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
M = box & skin & (gr > 0.735) & (Y > 165) & ~neartan & ~nearink
clean = M & (gr > 0.79) & (Y > 196)
cm = clean.astype(np.float32)
out = a.copy(); done = np.zeros((H, W), bool)
for s in (3, 6, 12):
    w = cv2.GaussianBlur(cm, (0, 0), s)
    num = np.stack([cv2.GaussianBlur(a[..., c] * cm, (0, 0), s) for c in range(3)], -1)
    ok = M & ~done & (w > 0.15)
    out[ok] = (num / np.maximum(w[..., None], 1e-4))[ok]; done |= ok
print('deghosted', int(done.sum()), 'of', int(M.sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
