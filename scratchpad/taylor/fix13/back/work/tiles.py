import sys
from common import *
Cp,Bp,out=sys.argv[1],sys.argv[2],sys.argv[3]
import os; os.makedirs(out,exist_ok=True)
C=load(Cp); B=load(Bp)
fig=~(bgmask2(C)&bgmask2(B))
TW,TH,f=200,250,3
n=0
for y0 in range(0,2450,TH):
    for x0 in range(380,1320,TW):
        x1,y1=min(x0+TW,W),min(y0+TH,H)
        if fig[y0:y1,x0:x1].mean()<0.02: continue
        a=cv2.resize(C[y0:y1,x0:x1],None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC)
        b=cv2.resize(B[y0:y1,x0:x1],None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC)
        sep=np.full((a.shape[0],6,3),255,np.float32)
        save(np.concatenate([a,sep,b],1),f'{out}/t_{y0:04d}_{x0:04d}.png'); n+=1
print(n)
