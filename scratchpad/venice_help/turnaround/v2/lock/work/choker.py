import sys, numpy as np, cv2
from PIL import Image
from scipy.interpolate import UnivariateSpline
SRC, DST = sys.argv[1], sys.argv[2]
A = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
E = np.load('band_edges.npy')
x = E[:,0].astype(float); t = E[:,1].astype(float); b = E[:,2].astype(float)
XL, XR = 796.6, 908.8            # band ends (outer edge, matches the neck outline)
sel = (x >= 803) & (x <= 899)
tx = np.r_[XL, x[sel], XR]; ty = np.r_[517.0, t[sel], 516.0]
sel2 = (x >= 797) & (x <= 909)
bx = np.r_[x[sel2]]; by = np.r_[b[sel2]]
Ts = UnivariateSpline(tx, ty, k=3, s=len(tx)*0.6)
Bs = UnivariateSpline(bx, by, k=3, s=len(bx)*0.6)
# 1) refill the neck strip just above the band at the left end with the flat neck-shadow tone (removes the smear and pale notch)
H, W = A.shape[:2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
from scipy.ndimage import gaussian_filter
fillc = np.array([127, 83, 77], np.float32)
rng0 = np.random.default_rng(3)
fn = gaussian_filter(rng0.normal(0, 1.0, (H, W)).astype(np.float32), 0.7)*1.5
reg = ((xx >= 795.5) & (xx <= 821) & (yy >= 503) & (yy <= Ts(xx) + 2)).astype(np.float32)
reg = gaussian_filter(reg, 0.8)
# fade out toward the right and top so it blends into the existing neck shadow
fade = np.clip((821 - xx)/5.0, 0, 1) * np.clip((yy - 502)/3.0, 0, 1)
ra = (reg*fade)[..., None]
A = A*(1-ra) + (fillc[None, None, :] + fn[..., None])*ra
# 2) redraw the left neck outline from y 497 to the band top (anti-aliased line, 2.4 px)
def seg_alpha(p0, p1, wid):
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1-x0, y1-y0; L2 = dx*dx+dy*dy
    tt = np.clip(((xx-x0)*dx + (yy-y0)*dy)/L2, 0, 1)
    d = np.hypot(xx-(x0+tt*dx), yy-(y0+tt*dy))
    return np.clip(wid/2 + 0.5 - d, 0, 1)
oa = seg_alpha((794.6, 499.0), (796.4, Ts(XL)+1.0), 2.6)
oa[:, 800:] = 0; oa[:495] = 0
line_col = np.array([62, 14, 12], np.float32)
A = A*(1-oa[..., None]) + line_col*oa[..., None]
# 3) render a matte band between Ts and Bs, ends at XL..XR, with 1 px AA
cols = np.arange(W, dtype=np.float32)
Tc = Ts(cols); Bc = Bs(cols)
ay = np.clip(yy - (Tc[None, :] - 0.5), 0, 1) * np.clip((Bc[None, :] + 0.5) - yy, 0, 1)
ax = np.clip(xx - (XL - 0.5), 0, 1) * np.clip((XR + 0.5) - xx, 0, 1)
alpha = ay*ax
alpha[:500] = 0; alpha[575:] = 0
rng = np.random.default_rng(7)
noise = rng.normal(0, 1.2, (H, W)).astype(np.float32)
from scipy.ndimage import gaussian_filter
noise = gaussian_filter(noise, 0.8)*2.0
base = np.array([5.5, 4.8, 4.4], np.float32)
# a barely-there matte falloff: very slightly lighter in the upper middle of the band, like the canon
rel = np.clip((yy - Tc[None, :])/np.maximum(Bc-Tc, 1)[None, :], 0, 1)
lift = 3.0*np.exp(-((rel-0.25)/0.25)**2)
band = base[None, None, :] + (noise + lift)[..., None]
edge = np.minimum(np.abs(yy - Tc[None, :]), np.abs(yy - Bc[None, :]))
edge = np.minimum(edge, np.minimum(np.abs(xx-XL), np.abs(xx-XR)))
rim = np.clip(1.6 - edge, 0, 1)[..., None]
band = band*(1-rim) + np.array([9, 1, 1], np.float32)*rim
A = A*(1-alpha[..., None]) + band*alpha[..., None]
Image.fromarray(np.clip(A, 0, 255).round().astype(np.uint8)).save(DST)
print('T at 797,850,908:', [round(float(Ts(v)),1) for v in (797,850,908)], 'B:', [round(float(Bs(v)),1) for v in (797,850,908)])
