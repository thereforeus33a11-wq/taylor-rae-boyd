import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/front/'
V='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
c=np.asarray(Image.open(F+'clothed_v16face.png').convert('RGB')).astype(int)
b=np.asarray(Image.open(F+'bare_v16face.png').convert('RGB')).astype(int)
c14=np.asarray(Image.open(V+'clothed_v14.png').convert('RGB')).astype(int)
b14=np.asarray(Image.open(V+'bare_v14.png').convert('RGB')).astype(int)
d=(np.abs(c-b).max(2)>8)
red=(c[...,0]>150)&(c[...,1]<90)&(c[...,2]<90)
dark=c.max(2)<60
shade=d&~red&~dark
lb=b.mean(2); lc=c.mean(2)
# highlights in bare (near-white / very bright) that ended up inside shadow
hl=shade&(lb>225)
lab,n=ndi.label(hl)
print('v16 shadow px',shade.sum(),'bare-highlight px inside shadow',hl.sum(),'blobs',n)
for i,sl in enumerate(ndi.find_objects(lab)):
    sz=(lab[sl]==i+1).sum()
    if sz>=3:
        ys,xs=sl
        print(' blob x',xs.start,xs.stop,'y',ys.start,ys.stop,'px',sz,'clothed mean',c[sl][lab[sl]==i+1].mean(0).round())
# same in v14
d14=(np.abs(c14-b14).max(2)>8)
red14=(c14[...,0]>150)&(c14[...,1]<90)&(c14[...,2]<90)
sh14=d14&~red14&(c14.max(2)>=60)
hl14=sh14&(b14.mean(2)>225)
print('v14 shadow px',sh14.sum(),'bare-highlight px inside shadow',hl14.sum())
# brightest pixels in the shadow band
for name,cc,sh in (('v14',c14,sh14),('v16',c,shade)):
    l=cc.mean(2)[sh]; print(name,'shadow luma p50/p95/p99/max',np.percentile(l,[50,95,99,100]).round(1))
