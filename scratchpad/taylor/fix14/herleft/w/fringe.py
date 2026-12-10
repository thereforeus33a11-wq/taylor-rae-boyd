import numpy as np, cv2, sys
from PIL import Image
p=sys.argv[1]
a=np.array(Image.open(p).convert('RGB')).astype(np.int32)
L=(a@np.array([299,587,114]))/1000.0
ch=a.max(-1)-a.min(-1)
bg=(np.abs(a-201).max(-1)<=4)
# true bg = big connected component(s) of bg
n,lab,st,_=cv2.connectedComponentsWithStats(bg.astype(np.uint8),4)
big=np.isin(lab,[i for i in range(1,n) if st[i,4]>5000])
adj=cv2.dilate(big.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&~big
cand=adj&(ch>14)&(L>90)
n2,lab2,st2,_=cv2.connectedComponentsWithStats(cand.astype(np.uint8),8)
print('cand px',int(cand.sum()),'comps',n2-1)
comps=sorted([(int(st2[i,4]),int(st2[i,0]),int(st2[i,1])) for i in range(1,n2)],key=lambda t:(t[2],t[1]))
# group by 40px rows for compact print
from collections import defaultdict
g=defaultdict(list)
for s,x,y in comps: g[(y//100)*100].append((x,y,s))
for k in sorted(g): print(k,g[k][:30])
