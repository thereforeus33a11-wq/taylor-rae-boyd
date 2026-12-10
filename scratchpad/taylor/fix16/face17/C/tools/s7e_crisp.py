"""s7e_crisp.py KIND SRC DST - cel-crisp the soft cast-shadow bands r1 leaves right against hair-lock ink on the skin
(bare: the long lock across her right eye and the forehead hairline). A skin pixel 2-5 px from ink that is clearly
darker than the lit skin around it is set to that lit skin colour, so the line goes ink -> AA -> skin in ~1.5 px as in
v14. The 1-px AA ring of the ink is kept. Eyes, nose, mouth, brows and everything below y 350 are left alone."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl
kind, src, dst = sys.argv[1:4]
img = cl.load_rgb(src).astype(np.float64)
Y = cl.luma(img)
R, G, B = img[..., 0], img[..., 1], img[..., 2]
ink = Y < 60
dist = ndi.distance_transform_edt(~ink)
skin = (G / np.maximum(R, 1) < 0.76) & (R > 120) & (R - B > 45)
zone = np.zeros(Y.shape, bool)
zone[207:350, 700:900] = True
hull = np.asarray(Image.open(os.path.join(cl.F17, 'C', 'work', 's4a_%s_eyehull.png' % kind)).convert('L')) > 127
zone &= ~ndi.binary_dilation(hull, iterations=5)
zone[280:336, 783:817] = False          # nose
zone[355:375, 775:825] = False          # mouth (below anyway)
lit = skin & (dist > 5)
# local lit-skin reference: 85th percentile of lit skin luma in a 15x15 window (computed on the zone's bbox)
y0, y1, x0, x1 = 200, 358, 690, 910
sub = np.where(lit[y0:y1, x0:x1], Y[y0:y1, x0:x1], np.nan)
ref = np.full(Y.shape, np.nan)
from numpy.lib.stride_tricks import sliding_window_view as swv
pad = np.pad(sub, 7, constant_values=np.nan)
win = swv(pad, (15, 15))
with np.errstate(all='ignore'):
    import warnings
    warnings.simplefilter('ignore')
    ref[y0:y1, x0:x1] = np.nanpercentile(win.reshape(win.shape[0], win.shape[1], -1), 85, axis=2)
cand = zone & skin & (dist >= 2) & (dist <= 5) & np.isfinite(ref) & (Y < ref - 12)
out = img.copy()
ys, xs = np.nonzero(cand)
for y, x in zip(ys, xs):
    a, b = max(y - 7, 0), max(x - 7, 0)
    w = lit[a:y + 8, b:x + 8] & (Y[a:y + 8, b:x + 8] >= ref[y, x] - 8)
    if w.sum() >= 5:
        out[y, x] = np.median(img[a:y + 8, b:x + 8][w], 0)
print(kind, 'crisped px', int(cand.sum()))
cl.save_rgb(dst, np.clip(np.round(out), 0, 255).astype(np.uint8))
