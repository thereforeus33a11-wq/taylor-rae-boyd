import numpy as np, cv2, sys
from PIL import Image
p=sys.argv[1]; thr=float(sys.argv[2]) if len(sys.argv)>2 else 25
a=np.array(Image.open(p).convert('RGB')).astype(np.float32)
L=a@np.array([.299,.587,.114],np.float32)
bgm=(np.abs(a-201).max(-1)<=4)
n,lab,st,_=cv2.connectedComponentsWithStats(bgm.astype(np.uint8),4)
big=np.isin(lab,[i for i in range(1,n) if st[i,4]>5000])
adj=cv2.dilate(big.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&~big
INK=np.array([22,14,16],np.float32); BG=np.array([201,201,201],np.float32)
t=np.clip((201-L)/(201-L.min()+1e-3),0,1)
t=np.clip((201-L)/(201-(INK@np.array([.299,.587,.114]))),0,1)
exp=BG[None,None]+t[...,None]*(INK-BG)
dev=np.abs(a-exp).max(-1)
cand=adj&(dev>thr)
n2,lab2,st2,_=cv2.connectedComponentsWithStats(cand.astype(np.uint8),8)
print(p,'cand px',int(cand.sum()),'comps',n2-1)
for i in range(1,n2): print('  ',int(st2[i,0]),int(st2[i,1]),int(st2[i,4]),'dev',int(dev[lab2==i].max()), tuple(a[lab2==i][0].astype(int)))
