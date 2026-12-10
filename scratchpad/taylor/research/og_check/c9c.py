import sys; sys.path.insert(0,"/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/og_check")
import numpy as np, json
from scipy import ndimage as ndi
from fk3 import analyse, load
f='9a2d88df-image.jpg'
for name,box in [('L',(300,1700,1000,2250)),('R',(1000,1850,1600,2300))]:
    A=analyse(f,box); x0,y0,x1,y1=box
    signed=np.load('signed_p1_%s.npy'%name); valid=np.load('valid_p1_%s.npy'%name)
    my,mx=A['mins']; my-=y0; mx-=x0
    print('==',name,'minima',len(my))
    for a,b in [(-400,-60),(-60,-40),(-40,-20),(-20,0),(0,20),(20,40),(40,60),(60,80),(80,100),(100,150)]:
        m=valid&A['valid']&(signed>=a)&(signed<b)
        cov=A['good'][m].mean()*100
        cnt=m[my,mx].sum()
        print(' %5d..%4d coverage %5.1f%%  minima/2500 %5.2f'%(a,b,cov,cnt/m.sum()*2500))
    json.dump([dict(x=float(x+x0),y=float(y+y0),diam=3) for y,x in zip(my,mx)],open('mins_p1_%s.json'%name,'w'))
