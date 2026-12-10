from load import *
import cv2
from scipy import ndimage as nd
v='E2_MB'
F=fin(v).astype(np.float32); B=m2(v).astype(np.float32)
U=cv2.resize(F,(3872,5806),interpolation=cv2.INTER_CUBIC)
D=(B-U).mean(2)
# halo/overshoot: B outside local min/max of U over 5x5 window
mx=nd.maximum_filter(U,(5,5,1)); mn=nd.minimum_filter(U,(5,5,1))
over=np.maximum(B-mx,mn-B).max(2)
print('overshoot >8 px',int((over>8).sum()),'>20',int((over>20).sum()),'max',over.max())
lab,n=nd.label(nd.binary_dilation(over>12,iterations=3))
objs=nd.find_objects(lab); rows=[]
for i,s in enumerate(objs):
    m=(lab[s]==i+1)&(over[s]>12); rows.append((int(m.sum()),float(over[s][m].max()),(s[1].start//2,s[0].start//2,s[1].stop//2,s[0].stop//2)))
rows.sort(reverse=True)
print('top overshoot clusters (1x boxes):');[print(r) for r in rows[:15]]
# noise in flat areas: high-pass std where U local range small
g=cv2.cvtColor(B.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
gu=cv2.cvtColor(np.clip(U,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
flat=(nd.maximum_filter(gu,7)-nd.minimum_filter(gu,7))<6
hp=g-cv2.GaussianBlur(g,(0,0),1.5); hpu=gu-cv2.GaussianBlur(gu,(0,0),1.5)
print('flat frac',flat.mean(),'hp std flat master',hp[flat].std(),'bicubic',hpu[flat].std())
# seam detection: column/row means of |D| low-passed
ad=np.abs(nd.gaussian_filter(D,2))
col=ad.mean(0); row=ad.mean(1)
dc=np.abs(np.diff(col)); dr=np.abs(np.diff(row))
print('largest col jumps',np.argsort(dc)[-6:]//1, np.sort(dc)[-6:])
print('largest row jumps',np.argsort(dr)[-6:], np.sort(dr)[-6:])
