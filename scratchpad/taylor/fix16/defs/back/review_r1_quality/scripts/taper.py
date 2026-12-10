import numpy as np, sys
from PIL import Image
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
c=np.array(Image.open(f'{T}/fix16/defs/back/bare_v16defs.png').convert('RGB')).astype(float)
b=np.array(Image.open(f'{T}/fix14/back/bare_v14.png').convert('RGB')).astype(float)
ink=np.array(Image.open(f'{T}/fix16/defs/back/out/back_bare_defs_ink.png').convert('RGBA')).astype(float)
L=lambda a:(0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2])
Lc,Lb=L(c),L(b)
A=ink[...,3]/255
print('spine: per-row ink coverage width (sum alpha) and peak alpha, x 824-840')
cov=[];
for y in range(892,946):
    a=A[y,824:840]; cov.append(a.sum())
    print(y,'cov %.2f peak %.2f'%(a.sum(),a.max()), 'drop sum %.0f'%(Lb[y,824:840]-Lc[y,824:840]).clip(0).sum())
cov=np.array(cov); pk=cov.max()
ys=np.arange(892,946)
nz=ys[cov>0.02]; print('visible tip top',nz.min(),'bottom',nz.max(),'peak cov',pk.round(2),'at',ys[cov.argmax()])
for d in [1,3,5,7,10,14,20]:
    yt=nz.min()+d; yb=nz.max()-d
    print('dist',d,'top frac %.2f'%(cov[yt-892]/pk),'bottom frac %.2f'%(cov[yb-892]/pk))
