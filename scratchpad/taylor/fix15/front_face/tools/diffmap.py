"""Regression check v14 vs v15face; writes regression_diffmap_{clothed,bare}.png (crop x450-1150, y0-620). Run from fix15/front_face."""
from PIL import Image; import numpy as np
for nm,v14,new in [('clothed','../../fix14/front/clothed_v14.png','clothed_v15face.png'),('bare','../../fix14/front/bare_v14.png','bare_v15face.png')]:
    a=np.asarray(Image.open(v14).convert('RGB')).astype(int); b=np.asarray(Image.open(new).convert('RGB')).astype(int)
    assert a.shape==b.shape, (a.shape,b.shape)
    d=np.abs(a-b).max(2); ch=d>0
    ys,xs=np.where(ch); print(nm,b.shape,'changed',ch.sum(),'bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max())
    low=ch.copy(); low[:441]=False
    ys2,xs2=np.where(low)
    if len(xs2):
        print('  changed below y441:',low.sum(),'x',xs2.min(),xs2.max(),'y',ys2.min(),ys2.max())
        for (x0,x1) in [(560,638),(638,703),(703,897),(897,960),(960,1040)]:
            m=low[:,x0:x1]
            if m.any(): yy,xx=np.where(m); print('   x%d-%d: %d px, y %d-%d, max diff %d'%(x0,x1,m.sum(),yy.min(),yy.max(),d[:,x0:x1][m].max()))
    vis=np.full(a.shape,255,np.uint8); vis[ch]=[255,0,0]; vis[(d>0)&(d<=8)]=[255,170,170]
    g=(a.mean(2)*0.35+160).astype(np.uint8)
    out=np.where(ch[...,None],vis,np.stack([g]*3,2))
    Image.fromarray(out.astype(np.uint8)).crop((450,0,1150,620)).save(f'regression_diffmap_{nm}.png')
