from load import *
from scipy import ndimage as nd
import cv2
v='E2_MB'
F=fin(v).astype(np.float32); A=m1(v).astype(np.float32); B=m2(v).astype(np.float32)
Bd=cv2.resize(B,(1936,2903),interpolation=cv2.INTER_AREA)
print('1x vs area(2x) maxabs',np.abs(A-Bd).max(),'mean',np.abs(A-Bd).mean())
d=np.abs(A-F).max(2)
print('1x vs final: mean',np.abs(A-F).mean(),'p99',np.percentile(d,99),'p99.9',np.percentile(d,99.9),'max',d.max())
# low-pass difference (design/colour change, not crispness)
for s in [1.5,3,6]:
    lp=np.abs(nd.gaussian_filter(A-F,(s,s,0))).max(2)
    print('lp sigma',s,'p99.9',np.percentile(lp,99.9),'max',lp.max(),'n>6',int((lp>6).sum()),'n>10',int((lp>10).sum()))
lp=np.abs(nd.gaussian_filter(A-F,(3,3,0))).max(2)
lab,n=nd.label(lp>5)
objs=nd.find_objects(lab)
rows=[]
for i,s in enumerate(objs):
    m=lab[s]==i+1
    rows.append((float(lp[s][m].max()),int(m.sum()),(s[1].start,s[0].start,s[1].stop,s[0].stop)))
rows.sort(reverse=True)
for r in rows[:40]: print(r)
# mean colour shift per channel over figure
mask=np.abs(F-F[5,5]).max(2)>10
print('mean signed diff in figure',(A-F)[mask].mean(0))
