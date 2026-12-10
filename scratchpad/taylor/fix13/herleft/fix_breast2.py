import sys; sys.path.insert(0,'tools')
from lib import *
import json
res={}
for f,y0,y1,xlo,xhi in [('w/C1a.png',614,642,652,676),('w/Gm2.png',586,644,652,676)]:
    img=load(f)
    p=outer_center(img,y0,y1,xlo,xhi)
    ys=np.arange(y0,y1)
    # robust smooth fit: quadratic in y
    co=np.polyfit(p[:,1],p[:,0],3); xs=np.polyval(co,ys)
    print(f, 'resid max', np.abs(np.polyval(co,p[:,1])-p[:,0]).max().round(2))
    for y,x in zip(p[:,1],p[:,0]):
        if int(y)%4==0: print(int(y), round(float(x),1), round(float(np.polyval(co,y)),1))
    prot=None
    if 'C1a' in f: prot=np.clip(cv2.dilate((mask('shirt')>0.3).astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32),0,1)
    out=rebuild_edge(img,xs,y0,y1,protect=prot)
    save(out,f)
