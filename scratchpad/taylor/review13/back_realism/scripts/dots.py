import sys, numpy as np, cv2
from PIL import Image
p=sys.argv[1]; out=sys.argv[2]
im=np.array(Image.open(p).convert('RGB')).astype(np.float32)
L=0.299*im[...,0]+0.587*im[...,1]+0.114*im[...,2]
med=cv2.medianBlur(L.astype(np.uint8),11).astype(np.float32)
dark=med-L
R,G,B=im[...,0],im[...,1],im[...,2]
# skin-ish background around: median colour warm
medR=cv2.medianBlur(im[...,0].astype(np.uint8),11).astype(np.float32)
medG=cv2.medianBlur(im[...,1].astype(np.uint8),11).astype(np.float32)
medB=cv2.medianBlur(im[...,2].astype(np.uint8),11).astype(np.float32)
skin=(medR>150)&(medR-medB>35)&(medR-medG>20)&(medR-medG<80)
cand=(dark>12)&skin
n,lab,st,cen=cv2.connectedComponentsWithStats(cand.astype(np.uint8),8)
rows=[]
for i in range(1,n):
    a=st[i,4]; w=st[i,2]; h=st[i,3]
    if a<1 or a>30: continue
    if max(w,h)>8: continue
    x,y=cen[i]
    d=dark[lab==i].max()
    col=im[lab==i].mean(0)
    rows.append((int(x),int(y),a,w,h,round(float(d),1),tuple(int(c) for c in col)))
np.save(out,np.array([(r[0],r[1],r[2],r[5]) for r in rows]))
for r in rows: print(*r)
