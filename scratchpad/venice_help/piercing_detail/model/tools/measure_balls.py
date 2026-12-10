# Spec section 5 checks for the black balls at 1x: brightest pixel (and where), UL-LR half, halo, contact shadow, size.
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import *
from scipy import ndimage as ndi
BALLS={'#3 vamp R':(823,472),'#4 vamp L':(857,469),'#2 brow top':(920,312),'#2 brow bot':(921,326),'#5 helix':(1001,361)}
def measure(path):
    im=load(path); L=im@np.array([.299,.587,.114],np.float32)
    res={}
    for k,(cx,cy) in BALLS.items():
        r=9; sub=L[cy-r:cy+r+1,cx-r:cx+r+1]
        dark=sub<110
        lab,n=ndi.label(dark); c=lab[r,r] if lab[r,r] else lab[r-1:r+2,r-1:r+2].max()
        if c==0: res[k]='none'; continue
        blob=ndi.binary_fill_holes(lab==c)
        # ball = dark blob plus bright specular holes inside it: take convex-ish fill via closing
        blob=ndi.binary_closing(blob,iterations=1)|blob
        if k.startswith('#2'):  # keep away from the brow line: clip to a disk of r 4.5
            yy,xx=np.mgrid[-r:r+1,-r:r+1]; blob&=(xx**2+yy**2)<=4.6**2
        ys,xs=np.nonzero(blob); my,mx=ys.mean(),xs.mean()
        # diameter from half-coverage area (luma-weighted coverage)
        skin=np.median(sub[~ndi.binary_dilation(blob,iterations=3)])
        area=blob.sum(); dia=2*np.sqrt(area/np.pi)
        yy,xx=np.mgrid[0:2*r+1,0:2*r+1]; d=np.sqrt((xx-mx)**2+(yy-my)**2); R=dia/2
        inside=d<=R-0.5
        ul=inside&((xx-mx)+(yy-my)<0); lr=inside&((xx-mx)+(yy-my)>0)
        b=np.where(inside,sub,-1); bi=np.unravel_index(np.argmax(b),b.shape)
        ring=(d>=R+0.5)&(d<=R+2.2)
        rul=ring&((xx-mx)+(yy-my)<-1); rlr=ring&((xx-mx)+(yy-my)>1)
        res[k]=dict(centre=(round(cx-r+mx,1),round(cy-r+my,1)),dia=round(dia,1),bright=int(sub[bi]),
                    bright_at=(int(bi[1]-mx),int(bi[0]-my)),ul_minus_lr=round(float(sub[ul].mean()-sub[lr].mean()),1),
                    halo=round(float(sub[ring].mean()-skin),1),lr_ring_minus_ul_ring=round(float(sub[rlr].mean()-sub[rul].mean()),1))
    return res
if __name__=='__main__':
    for p in sys.argv[1:]:
        print(p.rsplit('/',1)[-1])
        for k,v in measure(p).items(): print('  ',k,v)
