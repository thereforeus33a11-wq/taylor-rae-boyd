"""pathprof.py KIND x,y x,y ... : sample composite darkness and ink alpha across a resampled polyline.
prints per ~2px: pos, ink coverage width (sum alpha along normal +-4), composite min L, base min L, FWHM of darkness (composite vs local bg)"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
k=sys.argv[1]; step=float(sys.argv[2]); pts=np.array([[float(v) for v in s.split(',')] for s in sys.argv[3:]])
ink=np.array(Image.open(f'{T}/fix16/defs/front/out/front_{k}_defs_ink.png')).astype(float)
c=np.array(Image.open(f'{T}/fix16/defs/front/{k}_v16defs.png').convert('RGB')).astype(float)
b=np.array(Image.open(f'{T}/fix14/front/{k}_v14.png').convert('RGB')).astype(float)
Lc=c@[0.299,0.587,0.114]; Lb=b@[0.299,0.587,0.114]
A=ink[...,3]/255 if ink.shape[2]==4 else ink.mean(2)/255
seg=np.diff(pts,axis=0); sl=np.hypot(*seg.T); cum=np.r_[0,np.cumsum(sl)]
s=np.arange(0,cum[-1],step)
def samp(img,x,y): return ndi.map_coordinates(img,[y,x],order=1)
off=np.arange(-5,5.01,0.25)
for si in s:
    i=min(np.searchsorted(cum,si,side='right')-1,len(seg)-1); t=(si-cum[i])/sl[i]
    p=pts[i]+t*seg[i]; d=seg[i]/sl[i]; n=np.array([-d[1],d[0]])
    xs=p[0]+off*n[0]; ys=p[1]+off*n[1]
    a=samp(A,xs,ys); lc=samp(Lc,xs,ys); lb=samp(Lb,xs,ys)
    cov=a.sum()*0.25
    bg=np.median(np.r_[lc[:5],lc[-5:]]); dk=bg-lc; m=dk.max()
    fw=(dk>=m/2).sum()*0.25 if m>8 else 0
    bgb=np.median(np.r_[lb[:5],lb[-5:]]); dkb=bgb-lb; mb=dkb.max()
    fwb=(dkb>=mb/2).sum()*0.25 if mb>8 else 0
    print('%6.1f (%6.1f,%6.1f) cov %.2f  compL min %5.1f fwhm %.2f contrast %5.1f | base min %5.1f fwhm %.2f contrast %5.1f'%(si,p[0],p[1],cov,lc.min(),fw,m,lb.min(),fwb,mb))
