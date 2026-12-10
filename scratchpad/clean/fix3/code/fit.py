import sys; sys.path.insert(0,'code')
from z import *
from scipy import ndimage as nd
M=m2().astype(float); F=up2(fin()).astype(float)
L=lambda a:a@[0.299,0.587,0.114]
LF=L(F); LM=L(M)
best=[]
th=np.linspace(0,2*np.pi,180,endpoint=False)
for cx in np.arange(1878,1904,0.5):
  for cy in np.arange(2180,2212,0.5):
    for r in np.arange(12,24,0.5):
      xs=cx+r*np.cos(th); ys=cy+r*np.sin(th)
      up=np.sin(th)<0.2  # upper part + sides (exclude bottom where ring sits)
      v=nd.map_coordinates(LF,[ys[up],xs[up]],order=1).mean()
      vi=nd.map_coordinates(LF,[cy+(r-4)*np.sin(th[up]),cx+(r-4)*np.cos(th[up])],order=1).mean()
      vo=nd.map_coordinates(LF,[cy+(r+4)*np.sin(th[up]),cx+(r+4)*np.cos(th[up])],order=1).mean()
      best.append((v-0.5*(vi+vo),cx,cy,r))
best.sort(); print(best[:8])
# master ring mask
x0,y0,x1,y1=[2*v for v in (900,1060,996,1170)]
a=M[y0:y1,x0:x1]; m=(a[...,1]<185)&((a[...,0]-a[...,1])<38)
lab,n=nd.label(m); sz=nd.sum(m,lab,range(1,n+1)); print('comps',sorted(sz)[-4:])
k=1+np.argmax(sz); ring=lab==k
ys,xs=np.nonzero(ring); print('ring bbox 2x',xs.min()+x0,ys.min()+y0,xs.max()+x0,ys.max()+y0)
filled=nd.binary_fill_holes(ring); hole=filled&~ring
ys,xs=np.nonzero(hole); print('hole bbox',xs.min()+x0,ys.min()+y0,xs.max()+x0,ys.max()+y0, 'centroid',xs.mean()+x0,ys.mean()+y0)
np.save('work/ringmask_box.npy',np.array([x0,y0,x1,y1])); np.save('work/ringmask.npy',ring)
