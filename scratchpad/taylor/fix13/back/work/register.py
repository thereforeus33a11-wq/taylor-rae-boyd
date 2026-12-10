"""register gen to ref: global ECC affine (on non-clothing figure) + smoothed DIS flow.
usage: python register.py ref.png gen.png out.png [maxflow]"""
import sys, numpy as np, cv2
from PIL import Image
ref_p,gen_p,out_p=sys.argv[1:4]; MAXF=float(sys.argv[4]) if len(sys.argv)>4 else 6
W,H=1664,2496
R=np.array(Image.open(ref_p).convert('RGB')).astype(np.float32)
Gi=np.array(Image.open(gen_p).convert('RGB').resize((W,H),Image.LANCZOS)).astype(np.float32)
L=np.array(Image.open('/home/user/kyoko-agent/taylor/bare_v12/back_clothes_layer.png'))[...,3]>0
bg=np.array(Image.open('bgmask.png'))>0
def gray(a): return cv2.GaussianBlur(a.mean(2),(0,0),1.2)
rg,gg=gray(R),gray(Gi)
cl=cv2.dilate(L.astype(np.uint8),np.ones((41,41),np.uint8))>0
fig=cv2.dilate((~bg).astype(np.uint8),np.ones((25,25),np.uint8))>0
mask=(fig&~cl).astype(np.uint8)
warp=np.eye(2,3,dtype=np.float32)
crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6)
# coarse-to-fine
for s in [0.25,0.5,1.0]:
    rs=cv2.resize(rg,None,fx=s,fy=s); gs=cv2.resize(gg,None,fx=s,fy=s); ms=cv2.resize(mask,None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST)
    w=warp.copy(); w[:,2]*=s
    cc,w=cv2.findTransformECC(rs,gs,w,cv2.MOTION_AFFINE,crit,ms,5)
    warp=w.copy(); warp[:,2]/=s
    print('scale',s,'cc',round(cc,4))
print('affine',warp.round(4).tolist())
Ga=cv2.warpAffine(Gi,warp,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
# DIS flow ref->gen
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_ULTRAFAST)
dis.setFinestScale(0); dis.setPatchSize(12); dis.setPatchStride(4)
r8=np.clip(gray(R),0,255).astype(np.uint8); g8=np.clip(gray(Ga),0,255).astype(np.uint8)
flow=dis.calc(r8,g8,None)
# confidence: only outside clothing & on figure, then smooth fill
wgt=((fig&~cl)).astype(np.float32)
sig=14
num=np.stack([cv2.GaussianBlur(flow[...,i]*wgt,(0,0),sig) for i in range(2)],-1)
den=cv2.GaussianBlur(wgt,(0,0),sig)[...,None]
fl=num/(den+1e-4)
# fill low-confidence by larger blur
num2=np.stack([cv2.GaussianBlur(flow[...,i]*wgt,(0,0),60) for i in range(2)],-1); den2=cv2.GaussianBlur(wgt,(0,0),60)[...,None]
fl2=num2/(den2+1e-4)
a=np.clip(den/0.5,0,1)
fl=fl*a+fl2*(1-a)
fl=np.clip(fl,-MAXF,MAXF)
print('flow abs mean/max',np.abs(fl).mean(),np.abs(fl).max())
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
Gw=cv2.remap(Ga,xx+fl[...,0],yy+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
Image.fromarray(np.clip(Gw+0.5,0,255).astype(np.uint8)).save(out_p)
np.save(out_p+'.flow.npy',fl.astype(np.float16)); np.save(out_p+'.aff.npy',warp)
