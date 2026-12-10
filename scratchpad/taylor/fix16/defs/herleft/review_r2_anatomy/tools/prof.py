import numpy as np, json, sys
from PIL import Image
from scipy.ndimage import map_coordinates
from skimage.color import rgb2lab
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'
def L(path):
    a=np.asarray(Image.open(path).convert('RGB')).astype(float)/255
    return rgb2lab(a)[...,0], (a*255)
def polyline_samples(pts, step=5):
    pts=np.array(pts,float); out=[]
    seg=np.diff(pts,axis=0); ln=np.hypot(*seg.T); cum=np.r_[0,np.cumsum(ln)]
    for s in np.arange(0,cum[-1]+0.01,step):
        i=min(np.searchsorted(cum,s,side='right')-1,len(seg)-1)
        t=(s-cum[i])/ln[i]; p=pts[i]+t*seg[i]; n=np.array([-seg[i][1],seg[i][0]])/ln[i]
        out.append((s,p,n))
    return out
def profile(Lim, rgb, p, n, half=6, res=0.25):
    ts=np.arange(-half,half+res,res)
    xs=p[0]+ts*n[0]; ys=p[1]+ts*n[1]
    v=map_coordinates(Lim,[ys,xs],order=1)
    i=np.argmin(v); bg=np.median(np.r_[v[:8],v[-8:]])
    depth=bg-v[i]
    half_lvl=bg-depth/2; below=v<half_lvl
    fwhm=below.sum()*res
    c=[map_coordinates(rgb[...,k],[[p[1]+ts[i]*n[1]],[p[0]+ts[i]*n[0]]],order=1)[0] for k in range(3)]
    return depth,fwhm,ts[i],c
