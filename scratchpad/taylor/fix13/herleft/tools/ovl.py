# python ovl.py ref cand out  : cand with ref's dark lines in magenta
import sys, numpy as np
from PIL import Image
r=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int); c=np.array(Image.open(sys.argv[2]).convert('RGB')).copy()
d=r.sum(-1)<150
c[d]=(c[d]*0.3+np.array([255,0,255])*0.7).astype(np.uint8)
Image.fromarray(c).save(sys.argv[3])
