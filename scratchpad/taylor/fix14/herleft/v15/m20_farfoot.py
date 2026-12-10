"""far foot (bare): the strap-tan and sole-strip boundaries were hard pixel stairs; re-draw them as smooth AA tan steps (shapes kept)"""
from common import *
import sys
src=sys.argv[1] if len(sys.argv)>1 else 'w/m19_b.png'
dst=sys.argv[2] if len(sys.argv)>2 else 'w/m20_b.png'
im=load(src).astype(np.float32); L=lum(im)
RB=im[...,0]-im[...,2]
reg=box(674,2284,772,2318)
ink=L<125
S=reg&(RB>40)&(L>125)
W=S&~dil(ink,1)
pale=W&(L>160); tan=W&(L<=160)
# smooth mask shape
m=pale.astype(np.float32); w=W.astype(np.float32)
mb=cv2.GaussianBlur(m*w,(0,0),1.4)/np.maximum(cv2.GaussianBlur(w,(0,0),1.4),1e-3)
a=np.clip((mb-0.5)*2.4+0.5,0,1)
pc=ero(pale,1)&W; tc=ero(tan,1)&W
paleF=harmonic_fill(im,W&~pc,pc,iters=300)
tanF=harmonic_fill(im,W&~tc,tc,iters=300)
out=im.copy()
out[W]=(tanF*(1-a[...,None])+paleF*a[...,None])[W]
save(out,dst)
