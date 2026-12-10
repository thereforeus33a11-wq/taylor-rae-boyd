import sys
import numpy as np
from PIL import Image
src=sys.argv[1]
im=np.array(Image.open(src).convert('RGB')).astype(int)
r=int(sys.argv[2]) if len(sys.argv)>2 and not ',' in sys.argv[2] else 4
pts=[a for a in sys.argv[2:] if ',' in a]
for p in pts:
    x,y=map(int,p.split(','))
    patch=im[y-r:y+r+1,x-r:x+r+1].reshape(-1,3)
    m=np.median(patch,axis=0).astype(int)
    print(p, '#%02x%02x%02x'%tuple(m))
