import numpy as np, sys
from PIL import Image
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
f=sys.argv[1]; axis=sys.argv[2]; fixed=int(sys.argv[3]); a0=int(sys.argv[4]); a1=int(sys.argv[5]); hw=int(sys.argv[6]) if len(sys.argv)>6 else 0
im=np.asarray(Image.open(D+f).convert('RGB')).astype(float)
for t in range(a0,a1+1):
    if axis=='v': px=im[t,fixed-hw:fixed+hw+1].mean(0)
    else: px=im[fixed-hw:fixed+hw+1,t].mean(0)
    L=0.2126*px[0]+0.7152*px[1]+0.0722*px[2]
    print(t, '#%02X%02X%02X'%tuple(int(round(v)) for v in px), int(px[0]),int(px[1]),int(px[2]), 'Y%.0f'%L)
