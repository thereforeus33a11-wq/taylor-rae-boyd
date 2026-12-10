import sys, numpy as np
from PIL import Image
# usage: band.py src x0 x1 step y0 y1 [axis=col]  -> for each column, runs of pale-skin vs tan-skin pixels
src=sys.argv[1]; x0,x1,step,y0,y1=map(int,sys.argv[2:7]); axis=sys.argv[7] if len(sys.argv)>7 else 'col'
a=np.asarray(Image.open(src).convert('RGB')).astype(float)
def cls(p):
    R,G,B=p
    if R<120 or R<B+20: return '.'
    gr=G/R
    if B>200 and G>200: return 'H'
    if gr>=0.765: return 'P'
    if gr>=0.72: return 't'
    return 'T'
for x in range(x0,x1,step):
    line=a[y0:y1,x] if axis=='col' else a[x,y0:y1]
    s=''.join(cls(p) for p in line)
    print(x, s)
