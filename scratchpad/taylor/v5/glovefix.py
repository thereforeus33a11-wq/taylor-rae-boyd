"""Relight one glove: maroon -> lit red on the side of a split line facing the light.
python v5/glovefix.py src dst box ax0,ay0,ax1,ay1 yfing [soft]"""
import sys, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32); out = a.copy()
x0, y0, x1, y1 = map(int, sys.argv[3].split(',')); ax0, ay0, ax1, ay1 = map(float, sys.argv[4].split(',')); yf = float(sys.argv[5])
soft = float(sys.argv[6]) if len(sys.argv) > 6 else 6
c = a[y0:y1, x0:x1]; R, G, B = c[..., 0], c[..., 1], c[..., 2]; L = 0.3 * R + 0.59 * G + 0.11 * B
glove = (R > 80) & (R > G * 1.6) & (R > B * 1.3) & (B >= G * 1.05) & (L >= 42) & (L < 82)
yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
d = np.array([ax1 - ax0, ay1 - ay0]); d /= np.linalg.norm(d); n = np.array([-d[1], d[0]])
if n[0] < 0: n = -n                      # normal pointing image-right
s = (xx - ax0) * n[0] + (yy - ay0) * n[1]
w = np.clip((s + soft) / (2 * soft), 0, 1) * np.clip((yf - yy) / 8, 0, 1) * glove
ratio = np.array([182, 57, 53], np.float32) / np.array([112, 24, 43], np.float32)
out[y0:y1, x0:x1] = c * (1 + w[..., None] * (ratio - 1))
print('px', int((w > 0.5).sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[2])
