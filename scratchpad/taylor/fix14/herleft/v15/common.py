import sys, os
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
from lib import _g1d
import numpy as np, cv2
from PIL import Image
FX='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/'
V15=FX+'herleft/v15/'
HRD=FX+'herright/'
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def mir(a): return np.ascontiguousarray(a[:,::-1])
def loadm(p): return mir(load(p))
def box(x0,y0,x1,y1): return (xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1)
def dil(m,r):
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
    return cv2.dilate(m.astype(np.uint8),k).astype(bool)
def ero(m,r):
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
    return cv2.erode(m.astype(np.uint8),k).astype(bool)
def flood_interior(img, seed, bx, thr=100, close=1):
    """interior region enclosed by ink (L<thr) inside box bx (x0,y0,x1,y1), flood from seed (x,y)"""
    x0,y0,x1,y1=bx
    L=lum(img)[y0:y1,x0:x1]
    ink=(L<thr).astype(np.uint8)
    if close: ink=cv2.morphologyEx(ink,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    free=(1-ink).astype(np.uint8)
    m=np.zeros((y1-y0+2,x1-x0+2),np.uint8)
    ff=free.copy()
    cv2.floodFill(ff,m,(seed[0]-x0,seed[1]-y0),2)
    out=np.zeros((H,W),bool); out[y0:y1,x0:x1]=(ff==2)
    return out
def composite_ring(dst, src, fill, ring, valid_out, ink=INK):
    """dst outside, src inside fill; in the ring, src's ink AA re-mixed over dst's own (inpainted) skin."""
    Sd=harmonic_fill(dst, ring|fill, valid_out, iters=300)
    Ss=harmonic_fill(src, ring, valid_out, iters=300)
    Ls=lum(Ss); Lsrc=lum(src)
    a=np.clip((Ls-Lsrc)/np.maximum(Ls-18,1),0,1)
    out=dst.copy()
    out[fill]=src[fill]
    r=ring
    out[r]=(Sd[r]*(1-a[r][:,None])+ink*a[r][:,None])
    return out
