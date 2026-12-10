import sys, numpy as np, cv2
sys.path.insert(0,'../../tools')
import deflib as dl
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from sheet import SRC
M='../../tools/masks/'
def D_of(n):
    a=dl.load_rgb(SRC[n]); L=dl.luma(a); return dl.darkness(L,9)
skin={k:ndi.binary_erosion(dl.load_mask(M+'herright_%s_skin.png'%k),iterations=3) for k in ('bare','clothed')}
def kind(n): return 'bare' if n.endswith('b') else 'clothed'
D={}
names=['v07','v10','v11','v12c','v13c','v14ac','v14c','v12b','v13b','v14ab','v14b']
for n in names:
    d=D_of(n); d=np.where(skin[kind(n)],d,0); D[n]=d
np.savez_compressed('dmaps.npz',**D)
# lost maps
for k,olds,cur in [('bare',['v12b','v13b','v14ab'],'v14b'),('clothed',['v07','v10','v11','v12c','v13c','v14ac'],'v14c')]:
    base=dl.load_rgb(SRC[cur]).astype(float)
    old=np.max([D[o] for o in olds],0)
    lost=(old>18)&(D[cur]<old*0.45)
    kept=(old>18)&~lost
    newl=(D[cur]>18)&(old<8)
    ov=base*0.55+255*0.45
    ov[lost]=[230,0,0]; ov[kept]=[0,150,0]; ov[newl]=[0,0,230]
    Image.fromarray(ov.astype(np.uint8)).save('lost_%s.png'%k)
    for o in olds:
        lo=(D[o]>18)&(D[cur]<D[o]*0.45)
        ov=base*0.55+255*0.45; ov[lo]=[230,0,0]; ov[(D[o]>18)&~lo]=[0,150,0]
        Image.fromarray(ov.astype(np.uint8)).save('lost_%s_vs_%s.png'%(cur,o))
