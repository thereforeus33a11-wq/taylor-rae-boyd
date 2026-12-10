"""Feathered composite of the new face (680 px head-crop space) into the full-res clothed his-left view.
usage: python3 comp.py NEWHEAD_680.png OUT_FULL.png [sigma]"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

new_p, out_p = sys.argv[1], sys.argv[2]
sigma = float(sys.argv[3]) if len(sys.argv) > 3 else 2.5
SRC = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/final/clothed_hisleft.png'
BOX = (500, 40, 1180, 720)
# face / throat region in 680 crop coords (keeps source hair top, ear, strand, choker, shoulder)
POLY = [(112, 252), (160, 246), (200, 240), (250, 233), (292, 232), (296, 260), (296, 300),
        (297, 380), (298, 440), (299, 458), (300, 468), (296, 473), (284, 476), (262, 482),
        (240, 500), (150, 505), (122, 450), (118, 360), (108, 300)]
src = Image.open(SRC).convert('RGB')
head = src.crop(BOX)
new = Image.open(new_p).convert('RGB')
m = Image.new('L', (680, 680), 0)
ImageDraw.Draw(m).polygon(POLY, fill=255)
m = m.filter(ImageFilter.GaussianBlur(sigma))
mixed = Image.composite(new, head, m)
out = src.copy(); out.paste(mixed, BOX[:2])
out.save(out_p)
m.save(out_p.replace('.png', '_mask680.png'))
a = np.asarray(out, np.int16); b = np.asarray(src, np.int16)
diff = np.abs(a - b).max(2) > 0
ys, xs = np.nonzero(diff)
print(json.dumps({'changed_px': int(diff.sum()), 'bbox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]}))
