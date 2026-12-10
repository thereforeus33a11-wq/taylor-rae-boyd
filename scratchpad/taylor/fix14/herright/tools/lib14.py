import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib13 import *
from lib13 import _g1d
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herright/'
F13='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/'
TT='/home/user/kyoko-agent/taylor/'
BGC=np.array([201,201,202],np.float32)
def loadm(p):  # mirrored load
    return load(p)[:,::-1].copy()
def C13(): return load(F13+'herright/clothed_v13.png')
def B13(): return load(F13+'herright/bare_v13.png')
def L12c(): return loadm(TT+'herleft_v12.png')
def L12b(): return loadm(TT+'bare_v12/herleft_bare.png')
def L13c(): return loadm(F13+'herleft/clothed_v13.png')
def L13b(): return loadm(F13+'herleft/bare_v13.png')
def sat(a): return a.max(-1)-a.min(-1)
def bgmask(a, tol=7):
    """flat background connected to the border (4-conn)"""
    L=lum(a); cand=(sat(a)<8)&(np.abs(L-201)<tol)
    n,lab=cv2.connectedComponents(cand.astype(np.uint8),connectivity=4)
    border=np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]]))
    return np.isin(lab,[b for b in border if b!=0])
def box(m,x0,y0,x1,y1,v=True):
    m[y0:y1,x0:x1]=v; return m
def boxmask(boxes,shape=(2496,1664)):
    m=np.zeros(shape,bool)
    for b in boxes: m[b[1]:b[3],b[0]:b[2]]=True
    return m
def vfill(img, x0,x1,y0,y1, sy0,sy1, feather=1.0, mask=None):
    """replace a box with the per-column median of rows sy0..sy1 (for vertical structures: hair, limbs)"""
    out=img.copy(); src=np.median(img[sy0:sy1,x0:x1],axis=0)
    fill=np.broadcast_to(src[None],(y1-y0,x1-x0,3))
    m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=1
    if mask is not None: m*=mask
    if feather>0: m=np.maximum(cv2.GaussianBlur(m,(0,0),feather)*(m>0),0)
    sub=m[y0:y1,x0:x1][...,None]
    out[y0:y1,x0:x1]=img[y0:y1,x0:x1]*(1-sub)+fill*sub
    return out
def smooth_pale(img, x0,y0,x1,y1, lmin=190, sig=2.5, thr=3.0, line_thr=110, keep=None):
    """within a box, replace pale-skin pixels that deviate from a locally smoothed pale field (ghost
    lines, specks) with that field. Lines (dark) and non-pale pixels are untouched and not used."""
    out=img.copy(); L=lum(img)
    ol=cv2.dilate((L<line_thr).astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
    P=np.zeros((H,W),bool); P[y0:y1,x0:x1]=True; P&=(L>lmin)&~ol
    if keep is not None: P&=~keep
    sl=(slice(max(0,y0-15),y1+15),slice(max(0,x0-15),x1+15))
    Pc=((L>lmin)&~ol)[sl].astype(np.float32)
    num=cv2.GaussianBlur(img[sl]*Pc[...,None],(0,0),sig); den=cv2.GaussianBlur(Pc,(0,0),sig)[...,None]
    sm=num/np.maximum(den,1e-4)
    full=img.copy(); full[sl]=sm
    dev=np.abs(img-full).max(-1)
    bad=P&(dev>thr)
    bad=cv2.dilate(bad.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&P
    w=cv2.GaussianBlur(bad.astype(np.float32),(0,0),0.6); w=np.maximum(w,bad)*P
    out=img*(1-w[...,None])+full*w[...,None]
    return out,bad.sum()
def fill_masked(img, M, valid, sig=3.0, feather=0.6):
    """replace pixels in mask M (float/bool) by a normalised blur of `valid` pixels outside M"""
    M=np.asarray(M,np.float32); V=(np.asarray(valid,bool)&(M<0.05)).astype(np.float32)
    ys,xs=np.nonzero(M>0.01)
    if len(ys)==0: return img
    y0=max(0,ys.min()-25); y1=min(H,ys.max()+26); x0=max(0,xs.min()-25); x1=min(W,xs.max()+26)
    sl=(slice(y0,y1),slice(x0,x1))
    num=cv2.GaussianBlur(img[sl]*V[sl][...,None],(0,0),sig); den=cv2.GaussianBlur(V[sl],(0,0),sig)[...,None]
    sm=num/np.maximum(den,1e-4)
    w=np.clip(M[sl],0,1)
    if feather>0: w=np.maximum(w,cv2.GaussianBlur(w,(0,0),feather))
    out=img.copy(); out[sl]=img[sl]*(1-w[...,None])+sm*w[...,None]
    return out
