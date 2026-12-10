import sys
from freck_lib import *
from PIL import Image, ImageDraw
img = load(sys.argv[1])
med, skin = skin_median(img)
comps, d = components(img, med)
S = 8
crop = Image.fromarray(img[Y0:Y1, X0:X1].astype(np.uint8)).resize(((X1 - X0) * S, (Y1 - Y0) * S), Image.NEAREST)
dr = ImageDraw.Draw(crop)
for i, c in comps.items():
    if c['n'] > 40: continue
    x, y = (c['cx'] - X0 + 0.5) * S, (c['cy'] - Y0 + 0.5) * S
    dr.rectangle([(c['bx0'] - X0) * S, (c['by0'] - Y0) * S, (c['bx1'] - X0 + 1) * S, (c['by1'] - Y0 + 1) * S], outline=(0, 255, 0))
    dr.text((x + 6, y - 14), str(i), fill=(0, 0, 255))
for x in range(730, 915, 10):
    dr.line([((x - X0) * S, 0), ((x - X0) * S, 8)], fill=(255, 0, 255)); dr.text(((x - X0) * S + 2, 0), str(x), fill=(255, 0, 255))
for y in range(270, 340, 10):
    dr.line([(0, (y - Y0) * S), (8, (y - Y0) * S)], fill=(255, 0, 255)); dr.text((2, (y - Y0) * S + 2), str(y), fill=(255, 0, 255))
crop.save(sys.argv[2])
import pickle; pickle.dump(dict(comps=comps), open(sys.argv[2] + '.pkl', 'wb'))
