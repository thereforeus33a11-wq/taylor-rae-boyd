import sys
from PIL import Image
import numpy as np
# usage: col.py src x,y[,r] ...
im=np.array(Image.open(sys.argv[1]).convert('RGB'))
for a in sys.argv[2:]:
    p=a.split(','); x,y=int(p[0]),int(p[1]); r=int(p[2]) if len(p)>2 else 3
    patch=im[y-r:y+r+1,x-r:x+r+1].reshape(-1,3)
    m=np.median(patch,axis=0).astype(int)
    print(a,'#%02X%02X%02X'%tuple(m))
