import sys
from PIL import Image; import numpy as np
a=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
x0,x1,xs,y0,y1=map(int,sys.argv[2:7])
def c(p):
  r,g,b=p
  if r<100 and g<100: return 'K'
  if b>=r-5: return 'B'
  if r>150 and g<90: return 'R'
  d=r-g
  if d<55 and r>215: return 'P'
  if d<55 and r>190: return 'p'
  if d>=55 and r>215: return 'T'
  if d>=55 and r>165: return 't'
  return '?'
print('y0',y0)
for x in range(x0,x1,xs):
  print(x, ''.join(c(a[y,x]) for y in range(y0,y1)))
