# python reg.py ref.png gen.png out.png [maskmode] [box x0 y0 x1 y1] -> affine ECC register gen onto ref canvas
import sys, cv2, numpy as np
from PIL import Image
ref=np.array(Image.open(sys.argv[1]).convert('RGB'))
gen=np.array(Image.open(sys.argv[2]).convert('RGB'))
out=sys.argv[3]
H,W=ref.shape[:2]
CL='/home/user/kyoko-agent/taylor/bare_v12/herleft_clothes_layer.png'
cl=np.array(Image.open(CL))[...,3]>0
box=None
if len(sys.argv)>5: box=list(map(int,sys.argv[5:9]))
# initial: resize gen to canvas keeping aspect (fit width)
s=W/gen.shape[1]
g0=cv2.resize(gen,(W,int(round(gen.shape[0]*s))),interpolation=cv2.INTER_AREA)
if g0.shape[0]<H: g0=np.pad(g0,((0,H-g0.shape[0]),(0,0),(0,0)),mode='edge')
g0=g0[:H]
def gray(a): 
    g=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY).astype(np.float32)/255.
    return cv2.GaussianBlur(g,(0,0),1.5)
R=gray(ref); G=gray(g0)
m=(~cl).astype(np.uint8)
m=cv2.erode(m,np.ones((15,15),np.uint8))
# restrict to figure area (not flat bg) : gradient energy
fig=(np.abs(R-R[5,5])>0.03).astype(np.uint8); fig=cv2.dilate(fig,np.ones((25,25),np.uint8))
m=m*fig
if box is not None:
    bm=np.zeros_like(m); bm[box[1]:box[3],box[0]:box[2]]=1; m=m*bm
warp=np.eye(2,3,dtype=np.float32)
for sc in [0.25,0.5,1.0]:
    r=cv2.resize(R,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); g=cv2.resize(G,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    mm=cv2.resize(m,(r.shape[1],r.shape[0]),interpolation=cv2.INTER_NEAREST)
    w=warp.copy(); w[:,2]*=sc
    try:
        cc,w=cv2.findTransformECC(r,g,w,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6),mm,5)
    except cv2.error as e:
        print('ecc fail',sc,e); continue
    w[:,2]/=sc; warp=w
print('cc',cc,'warp',warp.tolist())
al=cv2.warpAffine(g0,warp,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
Image.fromarray(al).save(out)
np.save(out.replace('.png','_warp.npy'),warp)
