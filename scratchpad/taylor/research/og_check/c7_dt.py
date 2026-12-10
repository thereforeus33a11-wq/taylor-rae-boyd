import numpy as np
from PIL import Image
from scipy import ndimage as ndi
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
im=np.asarray(Image.open(D+'9a2d88df-image.jpg').convert('RGB')).astype(np.float32)
R,G,B=im[...,0],im[...,1],im[...,2]
grm=ndi.median_filter(G/np.maximum(R,1),size=(9,9))
denim=(B>R+5)
den=ndi.binary_opening(denim,structure=np.ones((3,3)))
dt=ndi.distance_transform_edt(~den)
def tanline(x,ya,yb):
    # from first non-denim pixel below denim block, find first y where grm<0.735 sustained 8px after pale >=0.765 seen
    col=grm[ya:yb,x]; d=den[ya:yb,x]
    # last denim pixel of top denim block
    idx=np.where(d)[0]
    if len(idx)==0: return None
    # first contiguous denim block from top: find end
    start=idx[0]; end=start
    for i in idx[1:]:
        if i-end<=3: end=i
        else: break
    seen=False
    for i in range(end+1,len(col)-8):
        if col[i]>0.765: seen=True
        if seen and np.all(col[i:i+8]<0.745): return ya+i, ya+end
    return None
out=[]
for side,xs,ya in [('L',range(360,925,10),1700),('R',range(1050,1545,10),1800)]:
    for x in xs:
        r=tanline(x,ya,2300)
        if r is None: continue
        y,hy=r; out.append((side,x,y,hy,dt[y,x]))
for o in out: print(o[0],o[1],'hem',o[3],'tanline',o[2],'vert',o[2]-o[3],'perp(DT)',round(float(o[4]),1))
