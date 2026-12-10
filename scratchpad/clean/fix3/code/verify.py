import sys; sys.path.insert(0,'code')
from z import *
from scipy import ndimage as nd
V=['E1_MA','E1_MB','E2_MA','E2_MB']; C='../'
A2={v:np.asarray(Image.open(C+f'master_2x/final_{v}_2x.png')).astype(int) for v in V}
A1={v:np.asarray(Image.open(C+f'master_1x/final_{v}_1x.png')).astype(int) for v in V}
for v in V:
  im=Image.open(C+f'master_2x/final_{v}_2x.png'); print(v,im.size,im.mode,Image.open(C+f'master_1x/final_{v}_1x.png').size)
  b=A2[v].reshape(2903,2,1936,2,3).mean((1,3)); print('  1x vs block mean of 2x max',np.abs(b-A1[v]).max())
  p2=np.asarray(Image.open(f'prev_masters/final_{v}_2x.png')).astype(int)
  d=np.abs(A2[v]-p2).max(2)>0; ys,xs=np.nonzero(d); print('  changed vs prev 2x',d.sum(),xs.min(),ys.min(),xs.max(),ys.max())
for a in V:
  for b in V:
    if a<b:
      for nm,A in (('2x',A2),('1x',A1)):
        d=np.abs(A[a]-A[b]).max(2)>0; ys,xs=np.nonzero(d)
        print(a,b,nm,d.sum(),(xs.min(),ys.min(),xs.max(),ys.max()) if d.any() else None)
