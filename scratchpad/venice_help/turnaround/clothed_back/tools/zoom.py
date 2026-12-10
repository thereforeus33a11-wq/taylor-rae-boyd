import sys, numpy as np
from PIL import Image, ImageDraw
# usage: zoom.py out f0 f1 img...   (crop fig-height fraction f0..f1, full width of figure bbox, equal scale)
out, f0, f1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); tiles=[]
for p in sys.argv[4:]:
    im = Image.open(p).convert('RGB'); a = np.asarray(im).astype(int)
    border = np.concatenate([a[:8].reshape(-1,3), a[-8:].reshape(-1,3)]); bg = np.median(border, axis=0)
    m = np.abs(a-bg).sum(2) > 45; rows = np.where(m.sum(1) > 3)[0]; t, b = rows[0], rows[-1]; H = b-t
    cols = np.where(m[int(t+0.93*H)])[0]; cx = (cols.min()+cols.max())//2
    box = (int(cx-0.22*H), int(t+f0*H), int(cx+0.22*H), int(t+f1*H)); c = im.crop(box)
    sc = 1000/c.size[1]; c = c.resize((int(c.size[0]*sc), 1000), Image.LANCZOS); tiles.append(c)
W = sum(t.size[0] for t in tiles); cv = Image.new('RGB', (W, 1000), 'white'); x=0
for t in tiles: cv.paste(t, (x,0)); x+=t.size[0]
d = ImageDraw.Draw(cv)
for i in range(1, 10): y=int(1000*i/10); d.line([(0,y),(W,y)], fill=(255,0,0))
cv.save(out); print(out, cv.size)
