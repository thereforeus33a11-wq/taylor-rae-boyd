"""Recolour saturated cyan rim light to the originals' muted grey-lavender.
python v5/rimfix.py src dst"""
import sys, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = 0.3 * R + 0.59 * G + 0.11 * B
sat = a.max(-1) - a.min(-1)
m = (B > R + 25) & (G > R + 15) & (R > 110) & (sat > 45) & (L > 140)
m[240:300, 700:920] = False   # eyes
k = np.clip((sat - 30) / 40, 0, 1) * m
tgt = np.stack([0.80 * L, 0.81 * L, 0.86 * L], -1)
out = a * (1 - k[..., None]) + tgt * k[..., None]
print('px', int(m.sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[2])
