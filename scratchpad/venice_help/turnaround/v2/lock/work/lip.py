import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
SRC, DST = sys.argv[1], sys.argv[2]
A = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
H, W = A.shape[:2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
cx, cy, rx, ry = 839.5, 468.5, 12.5, 4.2
m = (((xx-cx)/rx)**2 + ((yy-cy)/ry)**2 <= 1).astype(np.float32)
m = gaussian_filter(m, 1.3)
lum = A @ np.array([0.299, 0.587, 0.114], np.float32)
target = np.array([218, 172, 162], np.float32)       # warm skin form shadow (#D2A89D family), slightly lighter
tl = float(target @ np.array([0.299, 0.587, 0.114], np.float32))
t = target[None, None, :] * np.clip((lum/tl), 0.85, 1.15)[..., None]**0.35
a = (0.9*m)[..., None]
A = A*(1-a) + t*a
Image.fromarray(np.clip(A, 0, 255).round().astype(np.uint8)).save(DST)
