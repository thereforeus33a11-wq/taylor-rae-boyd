import json, sys, glob, numpy as np
from PIL import Image
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
src=sys.argv[1]; f=sys.argv[2]
im=np.asarray(Image.open(glob.glob(U+src+'*')[0]).convert('RGB')).astype(int)
D=json.load(open(f))
def lum(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
for name,sel in [('pale',lambda d:d.get('sd',0)<0),('tan',lambda d:d.get('sd',0)>=0)]:
    mins=[]
    for d in D:
        if not sel(d) or d['d']<5: continue
        x,y=int(d['x']),int(d['y']); r=max(2,int(d['d']/2))
        patch=im[y-r:y+r+1,x-r:x+r+1].reshape(-1,3)
        mins.append(patch[np.argmin(lum(patch))])
    mins=np.array(mins)
    if len(mins)==0: continue
    o=np.argsort(lum(mins)); m=mins[o]
    q=lambda p:'#%02X%02X%02X'%tuple(m[int(p*(len(m)-1))])
    print(name,len(m),'darkest-pixel per dot: p10',q(.1),'p25',q(.25),'median',q(.5),'p75',q(.75),'p90',q(.9))
