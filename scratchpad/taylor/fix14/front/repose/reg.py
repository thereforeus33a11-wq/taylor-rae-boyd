import numpy as np, cv2, sys, json
from PIL import Image
def ld(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def register(base, gen, mask=None, scale=0.5, iters=300):
    """affine-register gen (any size) onto base canvas. returns warped gen (base size) and 2x3 matrix (gen->base)."""
    H,W=base.shape[:2]
    g0=cv2.resize(gen,(W,H),interpolation=cv2.INTER_AREA)
    sx=gen.shape[1]/W; sy=gen.shape[0]/H
    a=cv2.cvtColor(base.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
    b=cv2.cvtColor(g0.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
    a_s=cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
    b_s=cv2.resize(b,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
    a_s=cv2.GaussianBlur(a_s,(0,0),1.5); b_s=cv2.GaussianBlur(b_s,(0,0),1.5)
    M=np.eye(2,3,dtype=np.float32)
    m=None
    if mask is not None:
        m=cv2.resize(mask.astype(np.uint8),(a_s.shape[1],a_s.shape[0]),interpolation=cv2.INTER_NEAREST)
    crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,iters,1e-6)
    cc,M=cv2.findTransformECC(a_s,b_s,M,cv2.MOTION_AFFINE,crit,m,5)
    M2=M.copy(); M2[:,2]/=scale
    # M2 maps base coords -> g0 coords (ECC warps input with WARP_INVERSE_MAP)
    out=cv2.warpAffine(g0,M2,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    return out,M2,cc
