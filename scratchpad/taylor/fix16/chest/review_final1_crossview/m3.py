import numpy as np
from PIL import Image
import sys
S=sys.argv[1]
def A(p): return np.array(Image.open(S+'/'+p).convert('RGB')).astype(int)
for tag,cp,bp in [('v14','fix14/front/clothed_v14.png','fix14/front/bare_v14.png'),('new','fix16/chest/clothed_v16chest.png','fix16/chest/bare_v16chest.png')]:
    c=A(cp); b=A(bp)
    red=(c[...,0]>150)&(c[...,1]<90)&(c[...,2]<90)
    lb=0.299*b[...,0]+0.587*b[...,1]+0.114*b[...,2]
    print('==',tag)
    print(' x   redtop redbot  bare-tanline(first row luma drop>15 below 600)')
    for x in range(645,805,10):
        ys=np.nonzero(red[560:680,x])[0]+560
        # tan line in bare: first y>=600 where luma drops by >15 vs 3 rows above, skipping ink (<80)
        tl=None
        for y in range(600,670):
            if lb[y,x]<lb[y-3,x]-15 and lb[y,x]>90: tl=y;break
        print(' %d %s %s  %s'%(x, ys.min() if len(ys) else None, ys.max() if len(ys) else None, tl))
