import sys; sys.path.insert(0,'tools')
from restore import *
from reink import reink
C1=load('w/s1_C.png'); B1=load('w/s1_B.png'); C=C13(); B=B13()
Lc=L13c(); Lb=L13b(); R12=L12c()
hm=np.load(F13+'herright/w/hand_mask.npy')
hk=cv2.dilate(hm.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))).astype(np.float32)
wh=np.clip(cv2.GaussianBlur(hk,(0,0),0.7)*1.2,0,1)
box=np.zeros((H,W),np.float32); box[940:1330,620:1010]=1
box=cv2.GaussianBlur(box,(0,0),2.0)
def rebase(cur, mir, v13):
    out=cur*(1-box[...,None])+mir*box[...,None]
    return out*(1-wh[...,None])+v13*wh[...,None]
C2=rebase(C1,Lc,C); B2=rebase(B1,Lb,B)
print('shared below shorts (C==B):', (np.abs(C2-B2).max(-1)[1160:1310,630:720]<1).mean())
ex=np.ones((H,W),bool); ex[935:1335,615:1015]=False
C2,_,_,_=restore_lines(C2,R12,excl=ex)
B2,_,_,_=restore_lines(B2,R12,excl=ex)
# shorts rear outline: v12 has a single clean line (herleft v13 doubled it with a white sliver)
ex=np.ones((H,W),bool); ex[985:1152,638:722]=False
C2,_,_,_=restore_lines(C2,R12,excl=ex,Zpx=6,check=False)
# buttock back contour (bare: waist to gluteal fold) as one smooth stroke; clothed shares it below the shorts
L=lum(B2); pts=[]
for y in range(1002,1306,12):
    xs=np.nonzero(L[y,600:760]<100)[0]; pts.append((600+xs[0]+2.0,float(y)))
same=(np.abs(C2-B2).max(-1)<1.5)
B2n=reink(B2,pts,R=7)
chg=np.abs(B2n-B2).max(-1)>0.5
yy=np.mgrid[0:H,0:W][0]
cp=chg&same&(yy>1156)
cp=cv2.dilate(cp.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&same
w=cv2.GaussianBlur(cp.astype(np.float32),(0,0),0.6); w=np.maximum(w,cp)
C2=C2*(1-w[...,None])+B2n*w[...,None]
B2=B2n
save(C2,'w/s2_C.png'); save(B2,'w/s2_B.png')
