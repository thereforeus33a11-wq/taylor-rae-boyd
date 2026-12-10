import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
for k,p in [('v14c',S+'/fix14/front/clothed_v14.png'),('Bc',S+'/fix16/front/B/clothed_v16face.png')]:
    a=np.asarray(Image.open(p).convert('RGB')).astype(int)
    R,G,B=a[...,0],a[...,1],a[...,2]
    red=(R>150)&(R-G>80)&(R-B>80)
    sub=red[100:260,600:1000]
    ys,xs=np.nonzero(sub); ys+=100; xs+=600
    print(k,'visor red bbox x',xs.min(),xs.max(),'centre',(xs.min()+xs.max())/2,'y',ys.min(),ys.max())
    for y in range(ys.min(),ys.max()+1,4):
        r=xs[ys==y]
        if len(r): print('  y%d red x %d-%d c%.1f'%(y,r.min(),r.max(),(r.min()+r.max())/2))
    # per column top and bottom of red
    print('  column top/bottom of red:')
    for x in range(xs.min()+2,xs.max(),12):
        c=ys[xs==x]
        if len(c): print('   x%d top %d bot %d  (mirror x%d)'%(x,c.min(),c.max(),1600-x))
