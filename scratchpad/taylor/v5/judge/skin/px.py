import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
pts=sys.argv[2:]
for p in pts:
    x,y=map(int,p.split(','))
    # 3x3 median
    import numpy as np
    a=np.array(im.crop((x-1,y-1,x+2,y+2))).reshape(-1,3)
    m=np.median(a,axis=0).astype(int)
    print(p, '#%02X%02X%02X'%tuple(m))
