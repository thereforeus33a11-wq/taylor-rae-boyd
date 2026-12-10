import sys,numpy as np
from PIL import Image
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D=T+'/fix16/defs/back'
k=sys.argv[1]; x0,x1=map(int,sys.argv[2].split(',')); ys=range(*map(int,sys.argv[3].split(',')))
b=np.array(Image.open(f'{T}/fix14/back/{k}_v14.png').convert('RGB')).astype(float)
c=np.array(Image.open(f'{D}/{k}_v16defs.png').convert('RGB')).astype(float)
L=lambda a:0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
lb,lc=L(b),L(c)
for y in ys:
    d=lb[y,x0:x1]-lc[y,x0:x1]
    i=int(np.argmax(d))
    print(y,'base',int(lb[y,x0+i]),'comp',int(lc[y,x0+i]),'rgb',tuple(int(v) for v in c[y,x0+i]),'at x',x0+i,' drops:',' '.join('%3d'%v for v in d))
