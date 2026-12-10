"""register a crop-edit result to the reference crop. returns aligned crop (canvas res)."""
from common import *
def reg_crop(ref_full, gen_path, box, maxflow=3.0, mask=None):
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0
    R=ref_full[y0:y1,x0:x1]
    G=np.array(Image.open(gen_path).convert('RGB').resize((w*4,h*4),Image.LANCZOS).resize((w,h),Image.LANCZOS)).astype(np.float32)
    rg=cv2.GaussianBlur(R.mean(2),(0,0),1.0); gg=cv2.GaussianBlur(G.mean(2),(0,0),1.0)
    warp=np.eye(2,3,dtype=np.float32)
    crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-7)
    m=None if mask is None else mask.astype(np.uint8)
    cc,warp=cv2.findTransformECC(rg,gg,warp,cv2.MOTION_AFFINE,crit,m,5)
    Ga=cv2.warpAffine(G,warp,(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fl=dis.calc(np.clip(rg,0,255).astype(np.uint8),np.clip(cv2.GaussianBlur(Ga.mean(2),(0,0),1.0),0,255).astype(np.uint8),None)
    fl=np.stack([cv2.GaussianBlur(fl[...,i],(0,0),6) for i in range(2)],-1); fl=np.clip(fl,-maxflow,maxflow)
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    Gw=cv2.remap(Ga,xx+fl[...,0],yy+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return Gw,cc
