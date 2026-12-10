"""s8_final.py KIND - candidate C final composite: every pixel outside the allowed head mask is v14's, byte for byte.
Writes C/{kind}_v17face.png and a seam overlay for checking."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl
kind = sys.argv[1]
src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(cl.F17, 'C', 'work', 's7_%s.png' % kind)
maskp = sys.argv[3] if len(sys.argv) > 3 else os.path.join(cl.F17, 'prep', 'allowed_mask_v16.png')
v14 = np.asarray(Image.open(cl.V14[kind]).convert('RGB'))
img = np.asarray(Image.open(src).convert('RGB'))
m = np.asarray(Image.open(maskp).convert('L')) > 127
out = np.where(m[..., None], img, v14)
Image.fromarray(out).save(os.path.join(cl.F17, 'C', '%s_v17face.png' % kind))
print('changed inside', int((np.abs(out.astype(int) - v14).max(-1) > 0).sum()),
      'outside', int(((np.abs(out.astype(int) - v14).max(-1) > 0) & ~m).sum()))
