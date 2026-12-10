import sys,numpy as np; from PIL import Image
x0,x1,y0,y1=map(int,sys.argv[1:5])
for p in sys.argv[5:]:
    a=np.asarray(Image.open(p).convert('RGB')).astype(int)
    s=a[y0:y1,x0:x1]; L=((0.3*s[...,0]+0.59*s[...,1]+0.11*s[...,2])//10).astype(int)
    print(p); print('    '+''.join(str((x0+i)%10) for i in range(x1-x0)))
    for j,r in enumerate(L): print(y0+j, ''.join('0123456789ABCDEFGHIJKLMNOPQ'[min(v,26)] for v in r))
