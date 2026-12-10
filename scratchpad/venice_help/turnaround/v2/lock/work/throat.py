import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
SRC, DST = sys.argv[1], sys.argv[2]
A = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
H, W = A.shape[:2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# 1) catchlight in his right pupil (image-left), canon-level brightness (#917D8C core)
cl = np.exp(-(((xx-774.2)**2 + (yy-372.3)**2)/(2*0.62**2)))
cl[(np.abs(xx-774) > 3) | (np.abs(yy-372) > 3)] = 0
A = A*(1-cl[..., None]) + np.array([150, 130, 145], np.float32)*cl[..., None]
# 2) faint Adam's apple: a small soft highlight on the throat midline with a short curved crease under it
hx, hy = 853.0, 523.0
hl = np.exp(-(((xx-hx)/4.2)**2 + ((yy-hy)/3.0)**2))
hl = gaussian_filter(hl, 0.6)
A = A + (hl*0.65)[..., None]*np.array([26, 20, 18], np.float32)[None, None, :]
# crease: arc y = cy + k*(x-hx)^2 opening upward, under the highlight
t = np.linspace(-5.0, 5.0, 200)
px = hx + t; py = hy + 5.0 - 0.09*t**2
d = np.full((H, W), 99.0, np.float32)
sub = (slice(510, 540), slice(840, 866))
X, Y = xx[sub], yy[sub]
dd = np.min(np.hypot(X[..., None]-px[None, None, :], Y[..., None]-py[None, None, :]), axis=-1)
idx = np.argmin(np.hypot(X[..., None]-px[None, None, :], Y[..., None]-py[None, None, :]), axis=-1)
taper = np.clip(1 - (np.abs(t[idx])/5.0)**2, 0, 1)
ca = np.zeros((H, W), np.float32)
ca[sub] = np.clip(0.75 + 0.5 - dd, 0, 1) * taper * 0.52
ca = gaussian_filter(ca, 0.45)
A = A*(1-ca[..., None]) + np.array([92, 48, 45], np.float32)*ca[..., None]
Image.fromarray(np.clip(A, 0, 255).round().astype(np.uint8)).save(DST)
