import sys
from PIL import Image
import numpy as np
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
src=sys.argv[1]; x=int(sys.argv[2]); y0=int(sys.argv[3]); y1=int(sys.argv[4])
a=np.array(Image.open(U+src).convert('RGB')).astype(int)
for y in range(y0,y1):
    r,g,b=a[y,x]; L=(r*299+g*587+b*114)//1000
    print(y, (r,g,b), L, '#'*(L//8))
