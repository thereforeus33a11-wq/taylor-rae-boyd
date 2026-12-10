import sys
import numpy as np
from PIL import Image
im=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
x0,x1,y0,y1,step=map(int,sys.argv[2:7])
for x in range(x0,x1,step):
    col=im[y0:y1,x]
    R,G,B=col[:,0],col[:,1],col[:,2]
    pale=(R>225)&(G>180)&(B>150)&(R-B>40)&(R-B<90)&(G-B>8)
    ink=(R+G+B)<150
    ys=np.where(pale)[0]
    inks=np.where(ink)[0]
    s=''
    if len(ys): s='pale %d-%d (n=%d)'%(ys.min()+y0,ys.max()+y0,len(ys))
    print(x, s, 'ink at', [i+y0 for i in inks[:3]], [i+y0 for i in inks[-2:]] if len(inks) else '')
