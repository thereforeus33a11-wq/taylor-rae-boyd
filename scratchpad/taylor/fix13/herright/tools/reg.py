import numpy as np, cv2
def ecc(ref, mov, mode='affine', mask=None, iters=300, init=None):
    """register mov to ref (both float RGB same size). returns warped mov and matrix"""
    g1=cv2.cvtColor(np.clip(ref,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
    g2=cv2.cvtColor(np.clip(mov,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
    g1=cv2.GaussianBlur(g1,(0,0),1.2); g2=cv2.GaussianBlur(g2,(0,0),1.2)
    wm={'affine':cv2.MOTION_AFFINE,'trans':cv2.MOTION_TRANSLATION,'euclid':cv2.MOTION_EUCLIDEAN,'homog':cv2.MOTION_HOMOGRAPHY}[mode]
    M=np.eye(3,3,dtype=np.float32) if mode=='homog' else np.eye(2,3,dtype=np.float32)
    if init is not None: M=init.astype(np.float32)
    crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,iters,1e-6)
    cc,M=cv2.findTransformECC(g1,g2,M,wm,crit,None if mask is None else mask.astype(np.uint8),5)
    h,w=ref.shape[:2]
    if mode=='homog': out=cv2.warpPerspective(mov,M,(w,h),flags=cv2.INTER_CUBIC+cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    else: out=cv2.warpAffine(mov,M,(w,h),flags=cv2.INTER_CUBIC+cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    return out,M,cc
