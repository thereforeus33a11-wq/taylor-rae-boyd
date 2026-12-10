import numpy as np, sys
from PIL import Image
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
f=sys.argv[1]; x0,x1,xs,y0,y1=map(int,sys.argv[2:7])
im=np.asarray(Image.open(D+f).convert('RGB')).astype(float)
Y=0.2126*im[...,0]+0.7152*im[...,1]+0.0722*im[...,2]
xs_=list(range(x0,x1+1,xs))
print('y   '+' '.join('%4d'%x for x in xs_))
for y in range(y0,y1+1):
    print('%4d '%y+' '.join('%4d'%Y[y,x] for x in xs_))
