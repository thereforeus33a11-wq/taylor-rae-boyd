import sys, numpy as np
from PIL import Image, ImageDraw
def bbox(im):
    a = np.asarray(im.convert('RGB')).astype(int)
    h, w, _ = a.shape
    # background estimate: median of border pixels
    border = np.concatenate([a[:8].reshape(-1,3), a[-8:].reshape(-1,3), a[:, :8].reshape(-1,3), a[:, -8:].reshape(-1,3)])
    bg = np.median(border, axis=0)
    d = np.abs(a - bg).sum(2)
    m = d > 45
    rows = np.where(m.sum(1) > 3)[0]; cols = np.where(m.sum(0) > 3)[0]
    return rows[0], rows[-1], cols[0], cols[-1], m
def widths(m, top, bot, fracs):
    out = {}
    for f in fracs:
        y = int(top + f*(bot-top))
        xs = np.where(m[y])[0]
        out[f] = (xs.min(), xs.max(), len(xs)) if len(xs) else None
    return out
out = sys.argv[1]; paths = sys.argv[2:]
H = 1400; tiles = []
for p in paths:
    im = Image.open(p).convert('RGB'); t, b, l, r, m = bbox(im)
    fig_h = b - t
    print(p.split('/')[-1], 'size', im.size, 'figure bbox y', t, b, 'x', l, r, 'fig_h', fig_h, 'top margin %.3f bottom margin %.3f' % (t/im.size[1], 1-b/im.size[1]))
    # silhouette widths at body fractions (excluding arms is hard; report filled px count)
    for f in [0.40, 0.45, 0.50, 0.55, 0.60, 0.65]:
        y = int(t + f*fig_h); xs = np.where(m[y])[0]
        # find central run around center col
        cx = (l + r)//2
        # segments
        segs = []; start = None
        row = m[y]
        for x in range(im.size[0]):
            if row[x] and start is None: start = x
            if not row[x] and start is not None:
                if x - start > 4: segs.append((start, x))
                start = None
        if start is not None: segs.append((start, im.size[0]))
        print('  f=%.2f' % f, [(round(s/fig_h,3), round((e-s)/fig_h,3)) for s, e in segs])
    pad = int(fig_h*0.03)
    crop = im.crop((0, max(0, t-pad), im.size[0], min(im.size[1], b+pad)))
    sc = H / crop.size[1]
    tiles.append(crop.resize((int(crop.size[0]*sc), H), Image.LANCZOS))
W = sum(t.size[0] for t in tiles)
canvas = Image.new('RGB', (W, H), (255,255,255)); x = 0
for t in tiles: canvas.paste(t, (x, 0)); x += t.size[0]
d = ImageDraw.Draw(canvas)
for i in range(1, 16):
    y = int(H*i/16); d.line([(0,y),(W,y)], fill=(255,0,0), width=1)
canvas.save(out); print('saved', out, canvas.size)
