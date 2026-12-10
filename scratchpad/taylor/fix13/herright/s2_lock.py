import sys; sys.path.insert(0,'tools')
from lib import *
C=load('w/C0a.png'); ref=C[30:590,640:1060].copy(); g=load('w/lock_reg.png')
h,w=ref.shape[:2]
P=poly([(283,178),(326,178),(332,300),(300,330),(262,372),(222,428),(186,432),(178,412),(238,332),(276,286)],shape=(h,w))>0.5
d=np.abs(g-ref).max(-1)
cand=(d>22)&P
cand=cv2.morphologyEx(cand.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
# fill holes
ff=cand.copy(); mm=np.zeros((h+2,w+2),np.uint8); cv2.floodFill(ff,mm,(0,0),1); holes=(ff==0); cand=(cand>0)|holes
n,lab,st,_=cv2.connectedComponentsWithStats(cand.astype(np.uint8),8)
keep=np.isin(lab,[i for i in range(1,n) if st[i,4]>200])
m=cv2.dilate(keep.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))).astype(bool)&P
a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.0)
out=ref*(1-a[...,None])+g*a[...,None]
np.save('w/lock_alpha.npy',a)
save(out,'w/lock_comp.png')
C2=C.copy(); C2[30:590,640:1060]=out; save(C2,'w/C0b.png')
vis=ref.copy(); vis[m]=vis[m]*0.5+np.array([0,255,0])*0.5; save(vis,'v/lock_mask.png')
