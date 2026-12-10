"""edgemap.py IMG OUT - qgate (a) ink edges with their 10-90 widths drawn at 4x: green <=1.75, yellow <=2.5, red wider."""
import sys, os, inspect
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
import qgate as q
src = inspect.getsource(q.ink_edges)
src = src.replace('def ink_edges(', 'def ink_edges_pos(')
src = src.replace('        widths.append(t90 - t10)', '        widths.append((t90 - t10, xs[i] - pad + box[0], ys[i] - pad + box[1]))')
src = src.replace('return np.array(widths), np.array(levels), int(ok.sum())', 'return widths')
ns = dict(vars(q))
exec(src, ns)
img = q.load_rgb(sys.argv[1])
W = ns['ink_edges_pos'](img)
x0, y0, x1, y1 = q.FACE_BOX
s = 4
im = Image.fromarray(np.clip(img[y0:y1, x0:x1], 0, 255).astype(np.uint8)).resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST)
d = ImageDraw.Draw(im)
for w, x, y in W:
    c = (0, 200, 0) if w <= 1.75 else ((255, 220, 0) if w <= 2.5 else (255, 0, 0))
    X, Y = (x - x0) * s + 2, (y - y0) * s + 2
    d.rectangle([X - 1, Y - 1, X + 1, Y + 1], fill=c)
im.save(sys.argv[2])
w = np.array([a[0] for a in W])
print(len(w), 'p50', np.percentile(w, 50).round(3), 'p75', np.percentile(w, 75).round(3), 'wide>2.5', int((w > 2.5).sum()))
