import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix2/code')
from common import *
x0,y0,x1,y1=780,200,1140,560
f=rd(FIN.format('E2_MB')); prev2=rd(FX+'/prev_masters/final_E2_MB_2x.png')[2*y0-40:2*y1+40,2*x0-40:2*x1+40]
fc=f[y0-20:y1+20,x0-20:x1+20]
def mk(a,cap):
    dx,dy=steep_field(lum(fc),alpha=a,cap=cap)
    h,w=dx.shape
    d2x=cv2.resize(dx,(2*w,2*h))*2; d2y=cv2.resize(dy,(2*w,2*h))*2
    o=warp(prev2,d2x,d2y); return cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA)
def usm(o,amt=0.6,s=0.8):
    k=np.ones((3,3),np.uint8); lo=cv2.erode(o,k); hi=cv2.dilate(o,k)
    return np.clip(o+amt*(o-cv2.GaussianBlur(o,(0,0),s)),lo,hi)
A=mk(3.0,1.1); B=mk(4.5,1.4); C=usm(A)
outs=[fc,A,B,C]
for n,o in zip('oABC',outs): print(n,bands(lum(o)[20:-20,20:-20])[2:])
cr=lambda o:cv2.resize(np.clip(o[20+160:20+330,20+100:20+290],0,255).astype(np.uint8),None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST)[:,:,::-1]
sep=np.full((680,4,3),(255,0,255),np.uint8)
cv2.imwrite(FX+'/look/p3_mouth.png',np.hstack([cr(outs[0]),sep,cr(A),sep,cr(B),sep,cr(C)]))
dx,dy=steep_field(lum(fc),alpha=3.0,cap=1.1); h,w=dx.shape
o2=warp(prev2,cv2.resize(dx,(2*w,2*h))*2,cv2.resize(dy,(2*w,2*h))*2)
for amt in [0.6,0.9]:
    D=cv2.resize(usm2(o2,lum(fc),amt=amt),(w,h),interpolation=cv2.INTER_AREA); print('D',amt,bands(lum(D)[20:-20,20:-20])[2:])
    outs.append(D)
cv2.imwrite(FX+'/look/p3_mouthD.png',np.hstack([cr(C),sep,cr(outs[-2]),sep,cr(outs[-1])]))
