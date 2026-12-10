import numpy as np, cv2, sys
from PIL import Image, ImageOps
def load(f,flip=False):
    im=Image.open(f).convert('RGB')
    if flip: im=ImageOps.mirror(im)
    a=np.asarray(im).astype(int)
    return a
def runs(row):
    x=np.where(row)[0]; r=[]
    if len(x)==0: return r
    s=p=x[0]
    for q in x[1:]:
        if q!=p+1: r.append((s,p)); s=q
        p=q
    r.append((s,p)); return [t for t in r if t[1]-t[0]>3]
for f,c,s,flip in [(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]=='1')]:
    a=load(f,flip)
    d=np.abs(a-a[5,5]).sum(2); m=d>45
    H=s-c
    for fr in [0.05,0.12,0.16,0.18,0.2,0.22,0.25,0.3,0.35,0.38,0.4,0.43,0.46,0.5,0.55,0.6,0.7,0.8,0.9,0.95,0.98]:
        y=int(c+fr*H)
        print(fr,y,[(int(p),int(q)) for p,q in runs(m[y])])
