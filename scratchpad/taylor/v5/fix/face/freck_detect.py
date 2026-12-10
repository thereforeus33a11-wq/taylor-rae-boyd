from PIL import Image; import numpy as np, cv2, sys
a=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
x0,y0,x1,y1=725,270,915,335
sub=a[y0:y1,x0:x1]
L=sub.mean(2)
med=np.stack([cv2.medianBlur(sub[:,:,c].astype(np.uint8),9) for c in range(3)],2).astype(np.float32)
Lm=med.mean(2)
d=Lm-L
# skin-ish: R>G, not hair (G/R<0.8)
R,G,B=sub[:,:,0],sub[:,:,1],sub[:,:,2]
skinmed=(med[:,:,1]/np.maximum(med[:,:,0],1)<0.78)&(Lm>120)
m=(d>14)&skinmed&(L>45)
m=m.astype(np.uint8)
n,lab,st,cen=cv2.connectedComponentsWithStats(m,8)
comps=[]
for i in range(1,n):
    x,y,w,h,area=st[i]
    cx,cy=cen[i]
    comps.append((x0+cx,y0+cy,w,h,area))
print('total',len(comps))
for c in sorted(comps,key=lambda c:(c[0])):
    print('%.1f %.1f w%d h%d a%d'%c)
np.save('freck_mask.npy',np.pad(m,0))
