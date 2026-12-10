#!/usr/bin/env python3
"""seams.py: straight vertical/horizontal tone steps inside smooth skin (no ink, no freckle) in the changed area.
A seam = a run of >= 12 consecutive rows (or columns) where the luma step across one pixel boundary is >= 1.6 with the
same sign while the steps 2 px either side are small (< 0.8 mean), i.e. a hard edge in an otherwise smooth fill."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
def run(p, refp, label):
    a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
    b=np.asarray(Image.open(refp).convert('RGB'))
    chg=(np.asarray(Image.open(p).convert('RGB'))!=b).any(-1)
    Y=a@np.array([.299,.587,.114],np.float32)
    r,g,bb=a[...,0],a[...,1],a[...,2]
    skin=(r-g>45)&(r>170)&(Y>130)&chg
    # smooth skin: no strong local gradient beyond seams (exclude freckles/ink by local range)
    rng=ndi.maximum_filter(Y,5)-ndi.minimum_filter(Y,5)
    smooth=skin&(rng<14)
    out=[]
    for axis,name in ((1,'vertical seam at x'),(0,'horizontal seam at y')):
        d=np.diff(Y,axis=axis)
        if axis==1:
            ok=smooth[:,1:]&smooth[:,:-1]; dpad=np.pad(d,((0,0),(2,2)),mode='edge')
            side=(np.abs(dpad[:,0:-4])+np.abs(dpad[:,4:]))/2
        else:
            ok=smooth[1:,:]&smooth[:-1,:]; dpad=np.pad(d,((2,2),(0,0)),mode='edge')
            side=(np.abs(dpad[0:-4,:])+np.abs(dpad[4:,:]))/2
        for sgn in (1,-1):
            hit=ok&(sgn*d>=1.6)&(side<0.8)
            # runs along the perpendicular direction
            st=np.ones((3,1)) if axis==1 else np.ones((1,3))
            lab,n=ndi.label(ndi.binary_closing(hit,structure=st),structure=np.ones((3,3)))
            for i,sl in enumerate(ndi.find_objects(lab)):
                mm=lab[sl]==i+1
                L=(sl[0].stop-sl[0].start) if axis==1 else (sl[1].stop-sl[1].start)
                Wd=(sl[1].stop-sl[1].start) if axis==1 else (sl[0].stop-sl[0].start)
                if L>=12 and Wd<=3:
                    mag=float(np.abs(d[sl][mm&hit[sl]]).mean()) if (mm&hit[sl]).any() else 0
                    out.append((name,sl[1].start,sl[0].start,sl[1].stop,sl[0].stop,L,mag))
    print(label,'straight tone seams in smooth skin:',len(out))
    for o in sorted(out,key=lambda o:-o[5])[:30]: print('   %s  box x%d-%d y%d-%d len %d step %.1f'%(o[0],o[1],o[3],o[2],o[4],o[5],o[6]))
    return out
for k in ('clothed','bare'):
    run(T+f'fix16/face17/final/{k}_v17face.png',T+f'fix14/front/{k}_v14.png','v17 '+k)
run(T+'fix14/front/clothed_v14.png',T+'fix16/face17/final/clothed_v17face.png','v14 clothed (ref)')
