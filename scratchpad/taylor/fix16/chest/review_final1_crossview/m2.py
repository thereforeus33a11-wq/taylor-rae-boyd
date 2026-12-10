import numpy as np
from PIL import Image
import sys
S=sys.argv[1]
def L(p):
    a=np.array(Image.open(S+'/'+p).convert('RGB')).astype(float)
    return a, 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
a0,l0=L('fix14/front/bare_v14.png'); a1,l1=L('fix16/chest/bare_v16chest.png')
for x in [690,709,720,740,760]:
    print('col',x)
    print(' y   v14  new')
    for y in range(500,665,4):
        print(' %d %5.1f %5.1f   %s'%(y,l0[y,x],l1[y,x], tuple(a1[y,x].astype(int))))
