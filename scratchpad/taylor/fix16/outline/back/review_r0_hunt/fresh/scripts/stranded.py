# find unchanged (v14) pixels stranded inside/next to the change mask whose colour differs from the changed fill around them
import numpy as np, sys, json
from PIL import Image
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
kind=sys.argv[1]
a=np.array(Image.open(f'{S}/fix14/back/{kind}_v14.png').convert('RGB')).astype(float)
b=np.array(Image.open(f'{S}/fix16/outline/back/{kind}_v16outline.png').convert('RGB')).astype(float)
m=np.array(Image.open(f'{S}/fix16/outline/back/{kind}_outline_change_mask.png'))>0
L=b@[0.299,0.587,0.114]
# local mean of changed, non-ink, non-bg-ish pixels in 5x5
ch=(m)&(L>60)
k=np.ones((7,7))
num=ndi.convolve(b*ch[...,None],k[...,None],mode='constant')
den=ndi.convolve(ch.astype(float),k,mode='constant')
mean=num/np.maximum(den,1)[...,None]
near=(~m)&(den>=20)&(L>60)
diff=np.abs(b-mean).max(2)
flag=near&(diff>18)
lab,n=ndi.label(ndi.binary_dilation(flag,iterations=2))
out=[]
for i,sl in enumerate(ndi.find_objects(lab)):
    f=flag[sl]&(lab[sl]==i+1)
    if f.sum()<3: continue
    ys,xs=np.nonzero(f)
    y0,x0=sl[0].start,sl[1].start
    out.append(dict(box=[int(x0+xs.min()),int(y0+ys.min()),int(x0+xs.max()),int(y0+ys.max())],n=int(f.sum()),dmax=float(diff[sl][f].max())))
out.sort(key=lambda d:-d['n']*d['dmax'])
for d in out[:80]: print(d)
print(len(out))
