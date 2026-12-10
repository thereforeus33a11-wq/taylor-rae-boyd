import sys; sys.path.insert(0,'tools')
from lib import *
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
B=load('w/B0a.png')
Hm=np.load('w/hand_img.npy').astype(np.float32); handD=np.load('w/hand_D.npy'); hand=np.load('w/hand_mask.npy')
glove=mask('glove')
wv=np.clip((yy-1040)/14.0,0,1)
wb=cv2.GaussianBlur(handD.astype(np.float32),(0,0),0.8)*wv
Bn=blend(B,Hm,wb)
# glove tan: pale from the wrist cuff to just past the knuckles = the glove footprint on the hand
gp=(glove>0.5)&cv2.dilate(hand.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
gp=cv2.morphologyEx(gp.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)).astype(bool)
P=np.clip(cv2.GaussianBlur(gp.astype(np.float32),(0,0),0.75),0,1)
sk=np.clip((skinness(Bn)-0.3)/0.4,0,1)
w=(P*sk)[...,None]
Bn=Bn+w*(pale_of(Bn)-Bn)
np.save('w/hand_pale.npy',P.astype(np.float16))
save(Bn,'w/B0b.png')
vis=np.concatenate([B[1030:1320,660:880],Bn[1030:1320,660:880]],1)
save(cv2.resize(vis,(vis.shape[1]*2,vis.shape[0]*2),interpolation=cv2.INTER_NEAREST),'v/hand_bare.png')
