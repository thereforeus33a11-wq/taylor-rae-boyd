"""s4_fix.py - drop freckle-sprite pixels that only got more orange (tint on near-zero-contrast sprite fringe:
same luma, higher chroma = tiny orange '+' specks). Usage: s4_fix.py BASE.png PASS1.png PASS2.png OUT.png"""
import sys
import numpy as np
from PIL import Image
L = lambda p: np.asarray(Image.open(p).convert('RGB')).astype(np.float64)
Yf = lambda a: a @ np.array([0.299, 0.587, 0.114])
ch = lambda a: a.max(2) - a.min(2)
s3, p1, p2 = L(sys.argv[1]), L(sys.argv[2]), L(sys.argv[3])
out = p2.copy()
d2 = np.abs(p2 - p1).max(2) > 0
bad2 = d2 & (Yf(p2) > Yf(p1) - 5) & (ch(p2) > ch(p1) + 6)
out[bad2] = p1[bad2]
d1 = np.abs(p1 - s3).max(2) > 0
bad1 = d1 & ~d2 & (Yf(p1) > Yf(s3) - 5) & (ch(p1) > ch(s3) + 6)
out[bad1] = s3[bad1]
print('reverted', int(bad2.sum()), int(bad1.sum()))
Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8)).save(sys.argv[4])
