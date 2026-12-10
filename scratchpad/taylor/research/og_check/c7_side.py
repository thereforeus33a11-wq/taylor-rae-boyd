import numpy as np
from PIL import Image
from scipy import ndimage as ndi
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
im=np.asarray(Image.open(D+'9a2d88df-image.jpg').convert('RGB')).astype(np.float32)
x0,y0,x1,y1=300,3200,1050,3800
c=im[y0:y1,x0:x1]; R,G,B=c[...,0],c[...,1],c[...,2]
grm=ndi.median_filter(G/np.maximum(R,1),size=(7,7))
den=ndi.binary_opening((B>R+5),structure=np.ones((3,3)))|((R+G+B)<150)
dt=ndi.distance_transform_edt(~den)
# scan along normal: for each x column, from denim bottom go down
res=[]
for x in range(400-x0,1000-x0,20):
    col=den[:,x]; idx=np.where(col)[0]
    if len(idx)==0: continue
    # last denim pixel of the first block from top
    end=idx[0]
    for i in idx[1:]:
        if i-end<=3: end=i
        else: break
    g=grm[end+1:,x]
    seen=False; tl=None
    for i in range(len(g)-6):
        if g[i]>0.76: seen=True
        if seen and np.all(g[i:i+6]<0.745): tl=end+1+i; break
    if tl is None: continue
    res.append((x+x0,end+y0,tl+y0,tl-end,round(float(dt[tl,x]),1),round(float(grm[end+3:tl-2,x].mean()),3) if tl-end>5 else None))
for r in res: print('x',r[0],'hem',r[1],'tan',r[2],'vert',r[3],'perp',r[4],'mean G/R in band',r[5])
