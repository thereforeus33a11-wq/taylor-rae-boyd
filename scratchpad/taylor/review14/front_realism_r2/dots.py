from PIL import Image
import numpy as np, cv2, sys
f=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); thr=float(sys.argv[6]) if len(sys.argv)>6 else 8
a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
L=a.mean(2)
med=cv2.medianBlur(np.clip(L,0,255).astype(np.uint8),9).astype(np.float32)
d=med-L
sub=d[y0:y1,x0:x1]
m=(sub>thr).astype(np.uint8)
n,lab,st,cen=cv2.connectedComponentsWithStats(m,8)
res=[]
for i in range(1,n):
    x,y,w,h,ar=st[i]
    if ar>40: continue
    ys,xs=np.where(lab==i)
    k=np.argmax(sub[ys,xs])
    py,px=ys[k]+y0,xs[k]+x0
    res.append((px,py,ar,round(float(sub[ys,xs].max()),1),tuple(int(v) for v in a[py,px]),tuple(int(v) for v in np.median(a[py-5:py+6,px-5:px+6].reshape(-1,3),0))))
for r in res: print(r)
print('count',len(res))
