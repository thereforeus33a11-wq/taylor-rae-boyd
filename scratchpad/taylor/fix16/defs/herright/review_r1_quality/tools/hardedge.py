"""Hard edges in the shading inside one material: a pixel pair (4-neighbours) where the layer darkens one
pixel by >= 4 luma and the other by < 1, while their v14 colours are within dE 12 (same skin), excluding ink."""
import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'
L=lambda a:(0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2])
for k in ['bare','clothed']:
    b=np.asarray(Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGB')).astype(float)
    c=np.asarray(Image.open(f'{H}/{k}_v16defs.png').convert('RGB')).astype(float)
    ink=np.asarray(Image.open(f'{H}/out/{k}_defs_ink.png').convert('RGBA'))[...,3]>0
    inkd=ndi.binary_dilation(ink,iterations=2)
    lab=dl.srgb_to_lab(b.astype(np.uint8)) if True else None
    d=L(b)-L(c)
    hits=np.zeros(d.shape,bool)
    for dy,dx in [(0,1),(1,0)]:
        A=d[:-dy or None,:-dx or None] if False else None
    H_,W_=d.shape
    for dy,dx in [(0,1),(1,0),(0,-1),(-1,0)]:
        ys=slice(max(dy,0),H_+min(dy,0)); ys2=slice(max(-dy,0),H_+min(-dy,0))
        xs=slice(max(dx,0),W_+min(dx,0)); xs2=slice(max(-dx,0),W_+min(-dx,0))
        d1=d[ys2,xs2]; d2=d[ys,xs]   # pixel p and neighbour q
        de=np.sqrt(((lab[ys2,xs2]-lab[ys,xs])**2).sum(-1))
        m=(d1<1)&(d2>=4)&(de<12)&~inkd[ys2,xs2]&~inkd[ys,xs]
        hits[ys2,xs2]|=m
    lab_,n=ndi.label(hits,np.ones((3,3)))
    print(k,'unshaded same-skin pixels next to >=4-luma shade:',hits.sum(),'in',n,'clusters')
    for i,sl in enumerate(ndi.find_objects(lab_)):
        cnt=(lab_[sl]==i+1).sum()
        ys,xs=np.nonzero(lab_[sl]==i+1)
        md=max(d[sl.start if False else sl[0].start+yy, sl[1].start+xx] for yy,xx in zip(ys,xs))
        # neighbour drop max
        y0,y1,x0,x1=sl[0].start,sl[0].stop,sl[1].start,sl[1].stop
        nd=d[max(y0-1,0):y1+1,max(x0-1,0):x1+1].max()
        print(f'   box ({x0},{y0})-({x1-1},{y1-1}) n {cnt} neighbour drop up to {nd:.1f}')
