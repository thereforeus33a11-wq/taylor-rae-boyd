import sys, numpy as np
from PIL import Image
im=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(float)
x0,y0,x1,y1=map(int,sys.argv[2].split(',')); k=int(sys.argv[3])
p=im[y0:y1,x0:x1].reshape(-1,3)
rng=np.random.default_rng(0); c=p[rng.choice(len(p),k,replace=False)]
for _ in range(40):
    d=((p[:,None,:]-c[None])**2).sum(-1); a=d.argmin(1)
    c=np.array([p[a==i].mean(0) if (a==i).any() else c[i] for i in range(k)])
cnt=np.bincount(a,minlength=k); o=np.argsort(-cnt)
for i in o: print('#%02X%02X%02X'%tuple(c[i].astype(int)), f"{100*cnt[i]/len(p):.1f}%")
