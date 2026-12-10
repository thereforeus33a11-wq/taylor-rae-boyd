from PIL import Image; import numpy as np, cv2, sys
img=sys.argv[1]
a=np.array(Image.open(img).convert('RGB')).astype(np.float32)
x0,y0=725,265
sub=np.load('freck_sub.npy') if img.endswith('Q13.png') else a[265:340,725:915]
med=np.load('freck_med.npy')
L=sub.mean(2); d=med.mean(2)-L
R,G,B=sub[...,0],sub[...,1],sub[...,2]
cand=(d>12)&(R>100)&(R<235)&(L>60)&(G/np.maximum(R,1)<0.75)
core=(d>30)&cand
n,lab=cv2.connectedComponents(cand.astype(np.uint8),connectivity=8)
comps=[]
for i in range(1,n):
    ys,xs=np.where(lab==i)
    if not core[ys,xs].any(): continue
    comps.append(dict(id=i,cx=xs.mean()+x0,cy=ys.mean()+y0,n=len(xs),dmax=d[ys,xs].max(),x0=xs.min()+x0,x1=xs.max()+x0,y0=ys.min()+y0,y1=ys.max()+y0))
np.save('freck_lab.npy',lab)
import json
json.dump(comps,open('freck_comps.json','w'),default=float)
def inbox(c,bx):
    return bx[0]<=c['cx']<=bx[1] and bx[2]<=c['cy']<=bx[3]
for name,bx in [('bridge',(801,834,283,312)),('Rcheek',(835,905,270,335)),('Lcheek',(728,790,270,335))]:
    cs=[c for c in comps if inbox(c,bx)]
    print(name,len(cs))
    for c in sorted(cs,key=lambda c:(c['cy'],c['cx'])):
        print('  id%d (%.1f,%.1f) n%d dmax%.0f bbox x%d-%d y%d-%d'%(c['id'],c['cx'],c['cy'],c['n'],c['dmax'],c['x0'],c['x1'],c['y0'],c['y1']))
