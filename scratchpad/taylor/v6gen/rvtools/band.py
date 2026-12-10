import sys
import numpy as np
from PIL import Image
f=sys.argv[1]; x0,x1,y0,y1=map(int,sys.argv[2:6]); step=int(sys.argv[7]) if len(sys.argv)>7 else 5
mode=sys.argv[6]  # 'v' scan columns, 'h' scan rows
a=np.asarray(Image.open(f).convert('RGB')).astype(float)
R,G,B=a[...,0],a[...,1],a[...,2]
pale=(R>190)&(G/np.maximum(R,1)>0.765)&(B<G)&(R>G)&(R-B>40)
tan=(R>140)&(G/np.maximum(R,1)<0.74)&(R>G)&(G>B)&(R-B>50)
ink=(R+G+B)<200
def ch(y,x):
    if ink[y,x]: return '#'
    if pale[y,x]: return 'P'
    if tan[y,x]: return 't'
    return '.'
if mode=='v':
    for x in range(x0,x1,step):
        print(x, ''.join(ch(y,x) for y in range(y0,y1)))
else:
    for y in range(y0,y1,step):
        print(y, ''.join(ch(y,x) for x in range(x0,x1)))
