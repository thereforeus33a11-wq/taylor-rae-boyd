import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ims={k:np.asarray(Image.open(p).convert('RGB')).astype(float) for k,p in [('canon','../him/him_front_Apose.png'),('paint','paint/front_detailed.png'),('model','model/front_detailed.png')]}
def luma(a): return a[...,0]*.299+a[...,1]*.587+a[...,2]*.114
balls={'3 vampR':(824,472),'4 vampL':(857,469),'2 browTop':(921,313),'2 browBot':(921,327),'5 helix':(1000,361),'10 ballL':(808,982),'10 ballR':(872,984)}
for name,(cx,cy) in balls.items():
    print('==',name)
    for k,a in ims.items():
        r=12
        sub=a[cy-r:cy+r+1,cx-r:cx+r+1]; L=luma(sub)
        dark = L<110 if not name.startswith('10') else None
        if dark is None:
            # silver ball: use canon-agnostic: pixels differing from skin a lot; skip
            dark = (np.abs(sub-np.array([225,180,170])).sum(2)>90)
        lab,n=ndi.label(dark)
        l=lab[r,r] if lab[r,r] else np.bincount(lab.ravel())[1:].argmax()+1
        m=lab==l
        ys,xs=np.nonzero(m)
        h=ys.max()-ys.min()+1; w=xs.max()-xs.min()+1
        ccy,ccx=ys.mean(),xs.mean()
        # brightest inside filled mask
        f=ndi.binary_fill_holes(m)
        Lm=np.where(f,L,-1); by,bx=np.unravel_index(Lm.argmax(),L.shape)
        ang=np.degrees(np.arctan2(-(by-ccy),bx-ccx))
        clock=((90-ang)/30)%12
        # rings
        d=ndi.distance_transform_edt(~f)
        ring1=L[(d>0)&(d<=1.5)].mean(); ring3=L[(d>3)&(d<=5)].mean()
        # lower-right vs upper-left contact
        yy,xx=np.mgrid[0:sub.shape[0],0:sub.shape[1]]
        lr=(d>0)&(d<=2.5)&(yy>ccy)&(xx>ccx); ul=(d>0)&(d<=2.5)&(yy<ccy)&(xx<ccx)
        dk=sub[m].min(0)
        print(f'  {k:6s} size {w}x{h} spec L={L[by,bx]:.0f} at {clock:.1f}h  ring1-ring3={ring1-ring3:+.1f}  LR-UL ring={L[lr].mean()-L[ul].mean():+.1f}  body median {np.median(sub[f],0).astype(int)} darkest {dk.astype(int)}')
