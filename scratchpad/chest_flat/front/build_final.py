import cv2, numpy as np, sys
sys.path.insert(0,'.')
from build_mask import mask
from print_transplant import X0,Y0,X1,Y1
def pec_field(H,W,xc=842.0,strength=1.0):
    """multiplicative shading field: <1 below the lower pec border (soft shadow), >1 just above it (soft light)."""
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    f=np.ones((H,W),np.float32)
    for s in (-1,1):
        u=(xx-xc)*s            # distance from midline toward this side
        t=np.clip((u-10)/140.0,0,1)
        # lower pec border: flat near sternum, rising toward the armpit
        yb=774-10*t-34*t**3
        side=(u>4)&(u<168)
        d=yy-yb                # >0 below the border
        wx=np.clip((u-4)/26,0,1)*np.clip((168-u)/30,0,1)   # fade at sternum and at the side
        shadow=np.exp(-np.clip(d,0,None)/9.0)*(d>0)*np.clip(d/3.0,0,1)
        light=np.exp(-np.clip(-d,0,None)/22.0)*(d<=0)
        g=1-0.13*strength*shadow*wx+0.07*strength*light*wx*np.clip((yy-690)/40,0,1)
        f=np.where(side,f*g,f)
    return f
def build(Vpath, newpath, out, pec=0.0, sig=2.0):
    O=cv2.imread('orig_front.png').astype(np.float32)
    V=cv2.imread(Vpath).astype(np.float32)
    VP=V.copy(); VP[Y0:Y1,X0:X1]=cv2.imread(newpath).astype(np.float32)
    if pec>0:
        f=pec_field(*O.shape[:2],strength=pec)[...,None]
        VP=VP*f
    m=mask(sig)
    LO=O.mean(2); LV=VP.mean(2)
    dis=(np.abs(LO-LV)>40)&(m>0)&(m<1)
    m=np.where(dis,(m>0.5).astype(np.float32),m)
    C=O*(1-m[...,None])+VP*m[...,None]
    C=np.clip(np.round(C),0,255).astype(np.uint8)
    cv2.imwrite(out,C); return C
if __name__=='__main__':
    build(sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]) if len(sys.argv)>4 else 0.0)
