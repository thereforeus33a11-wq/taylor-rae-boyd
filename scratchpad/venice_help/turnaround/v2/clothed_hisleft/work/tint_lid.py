"""Nudge the new lid colour toward the canon rose-mauve shadow (luminance kept). No image model.
usage: python3 tint_lid.py IN_FULL.png OUT_FULL.png [strength]"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
inp, outp = sys.argv[1], sys.argv[2]
k = float(sys.argv[3]) if len(sys.argv) > 3 else 0.55
SRC = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/final/clothed_hisleft.png'
OX, OY = 500, 40
full = Image.open(inp).convert('RGB')
a = np.asarray(full, np.float32).copy()
src = np.asarray(Image.open(SRC).convert('RGB'), np.float32)
# canon lid colour sampled from the old profile lid (crop coords x 222-258, y 287-293)
T = src[OY + 287:OY + 294, OX + 222:OX + 258].reshape(-1, 3).mean(0)
LID = [(218, 286), (232, 283.5), (250, 283.5), (268, 284.5), (282, 287), (289, 289.5), (278, 293),
       (262, 296), (245, 298.5), (230, 300), (220, 300), (215, 295)]
m = Image.new('L', full.size, 0)
ImageDraw.Draw(m).polygon([(x + OX, y + OY) for x, y in LID], fill=255)
m = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255.0
L = a.mean(2, keepdims=True)
w = np.clip((L - 95) / 45, 0, 1) * m * k          # leave the liner and crease line alone
tgt = T * (L / T.mean())
a = a * (1 - w) + tgt * w
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(outp)
print('ok', outp, 'target', T.round())
