import sys; sys.path.insert(0,'tools')
from lib import *
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
x0,y0=660,1000
Hd=np.zeros((H,W,3),np.float32); hd=load('w/hand_seedream-v5-pro-edit__0.png'); Hd[y0:y0+hd.shape[0],x0:x0+hd.shape[1]]=hd
hand=np.load('w/hand_mask.npy')
handD=cv2.dilate(hand.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype(bool)
glove=mask('glove')
A=np.load('w/hl_garmA.npy').astype(np.float32)
# colour-match the generated hand to the C0c tan skin (fit on the visible skin outside the shorts, near the hand)
C=load('w/C0c.png')
ring=(cv2.dilate(handD.astype(np.uint8),np.ones((25,25),np.uint8)).astype(bool))&~handD&(yy>1250)&(yy<1330)&(skinness(C)>0.8)&(lum(C)>110)
coef=[]
for c in range(3):
    a=np.polyfit(Hd[...,c][ring],C[...,c][ring],1); coef.append(a)
print('colfit',np.round(coef,3), 'n',ring.sum())
Hm=Hd.copy()
for c in range(3): Hm[...,c]=Hd[...,c]*coef[c][0]+coef[c][1]
sk=np.clip((skinness(Hd)-0.3)/0.4,0,1)[...,None]
Hm=Hd*(1-sk)+Hm*sk
np.save('w/hand_img.npy',Hm.astype(np.float16)); np.save('w/hand_D.npy',handD)
# ---- clothed: fingers below the glove ----
regc=handD&(A<0.5)&(yy>1150)
wc=cv2.GaussianBlur(regc.astype(np.float32),(0,0),0.8)*(A<0.5)
Cn=blend(C,Hm,wc)
save(Cn,'w/C0d.png')
vis=np.concatenate([C[1150:1320,680:860],Cn[1150:1320,680:860]],1)
save(cv2.resize(vis,(vis.shape[1]*3,vis.shape[0]*3),interpolation=cv2.INTER_NEAREST),'v/hand_clothed.png')
