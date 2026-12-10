import sys; sys.path.insert(0,'code')
from z import *
F=up2(fin()); M=m2()
x0,y0,x1,y1=[int(v) for v in sys.argv[1:5]]; k=int(sys.argv[5])
outs=[]
for A in (F,M):
  z=zoom(A[y0:y1,x0:x1].copy(),k)
  for i in range(0,x1-x0,5):
    z[:,i*k]=(0,255,0) if (x0+i)%10==0 else (0,120,0)
  for j in range(0,y1-y0,5):
    z[j*k,:]=(0,255,0) if (y0+j)%10==0 else (0,120,0)
  outs.append(z)
Image.fromarray(np.concatenate(outs,1)).save('look/'+sys.argv[6]+'')
print('green bright lines at multiples of 10; x from',x0,'y from',y0)
