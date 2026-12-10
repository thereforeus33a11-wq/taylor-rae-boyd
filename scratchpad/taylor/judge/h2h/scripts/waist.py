import sys
import numpy as np
from PIL import Image
f=sys.argv[1]; y0,y1=int(sys.argv[2]),int(sys.argv[3])
im=np.array(Image.open(f).convert('RGB')).astype(int)
h,w,_=im.shape; cx=w//2
for y in range(y0,y1,20):
    r=im[y]
    # skin: r>g>b, r-b>40, not hair (hair is pale yellow: r>220 & g>200)
    sk=(r[:,0]-r[:,2]>45)&(r[:,0]>150)&~((r[:,0]>215)&(r[:,1]>195))
    # find contiguous run around center
    # walk from center
    c=cx
    if not sk[c]:
        # find nearest skin
        idx=np.where(sk)[0]
        if len(idx)==0: print(y,'none'); continue
        c=idx[np.argmin(abs(idx-cx))]
    l=c
    miss=0
    while l>0 and miss<6:
        l-=1; miss = 0 if sk[l] else miss+1
    r_=c; miss=0
    while r_<w-1 and miss<6:
        r_+=1; miss = 0 if sk[r_] else miss+1
    print(y,l+6,r_-6,r_-l-12)
