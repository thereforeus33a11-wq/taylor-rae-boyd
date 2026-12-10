import sys, numpy as np, cv2
sys.path.insert(0,sys.argv[0].rsplit('/',1)[0] if '/' in sys.argv[0] else '.')
from fig import load, W, H
def ecc(ref, mov, box=None, model=cv2.MOTION_AFFINE, sc=0.5):
    """warp matrix mapping ref coords -> mov coords (for cv2.warpAffine with WARP_INVERSE_MAP)"""
    g=lambda a: cv2.GaussianBlur(cv2.resize(cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2GRAY),None,fx=sc,fy=sc),(5,5),0).astype(np.float32)/255
    r=g(ref); m=g(mov)
    msk=None
    if box:
        x0,y0,x1,y1=[int(v*sc) for v in box]; msk=np.zeros(r.shape,np.uint8); msk[y0:y1,x0:x1]=1
    Wm=np.eye(2,3,dtype=np.float32)
    crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-6)
    cc,Wm=cv2.findTransformECC(r,m,Wm,model,crit,msk,5)
    Wm[:,2]/=sc
    return cc,Wm
def warp(a,Wm):
    return cv2.warpAffine(a.astype(np.float32),Wm,(W,H),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
if __name__=='__main__':
    ref=load(sys.argv[1])
    for p in sys.argv[2:]:
        mov=load(p)
        for name,box in (('head',(560,60,1060,480)),('whole',None),('legs',(500,1300,1200,2450))):
            try:
                cc,Wm=ecc(ref,mov,box); print(p,name,round(cc,4),Wm.round(4).tolist())
            except Exception as e: print(p,name,'fail',e)
