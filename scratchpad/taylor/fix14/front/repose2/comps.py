import numpy as np, cv2, sys
from PIL import Image
from seg2 import ld, classify
def comps(a, thr=110, dil=1):
    L=0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
    ink=(L<thr).astype(np.uint8)
    if dil: ink=cv2.dilate(ink,np.ones((3,3),np.uint8),iterations=dil)
    n,lab=cv2.connectedComponents((1-ink).astype(np.uint8),connectivity=4)
    return n,lab,ink
if __name__=='__main__':
    a=ld(sys.argv[1]); n,lab,ink=comps(a)
    rng=np.random.RandomState(1); pal=rng.randint(40,255,(n,3)).astype(np.uint8); pal[0]=0
    o=pal[lab]; o[ink>0]=0
    Image.fromarray(o).crop((400,250,1300,1250)).save(sys.argv[2])
    print(n)
