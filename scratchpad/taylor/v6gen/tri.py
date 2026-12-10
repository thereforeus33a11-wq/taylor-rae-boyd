import sys
from PIL import Image
# python tri.py out.png src cur new  box... (x0 y0 x1 y1 sc)*
out, A_, B_, C_ = sys.argv[1:5]; rest = list(map(int, sys.argv[5:]))
rows = []
for i in range(0, len(rest), 5):
    x0, y0, x1, y1, sc = rest[i:i + 5]
    ims = [Image.open(p).convert('RGB').crop((x0, y0, x1, y1)) for p in (A_, B_, C_)]
    w, h = ims[0].size
    s = Image.new('RGB', (w * 3 + 4, h), (255, 255, 255))
    for k, im in enumerate(ims): s.paste(im, (k * (w + 2), 0))
    rows.append(s.resize(((w * 3 + 4) * sc, h * sc), Image.NEAREST if sc > 2 else Image.LANCZOS))
W = max(r.width for r in rows); H = sum(r.height + 6 for r in rows)
o = Image.new('RGB', (W, H), (255, 255, 255)); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height + 6
o.save(out); print(o.size)
