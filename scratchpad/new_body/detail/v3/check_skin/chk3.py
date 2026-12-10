import numpy as np
from PIL import Image
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
T=np.array(Image.open(B+'tall5/T5.png').convert('RGB')).astype(int)
A=np.array(Image.open(B+'detail/cand_A.png').convert('RGB')).astype(int)
C=np.array(Image.open(B+'detail/v3/cand_A3.png').convert('RGB')).astype(int)
g=T.mean(2)
print('<25: A vs T',(np.abs(A-T).max(2)[g<25]>0).sum(),'C vs T',(np.abs(C-T).max(2)[g<25]>0).sum())
print('region 930-946 x 370-382 y')
for y in range(370,382):
  print(y, ' '.join('%3d/%3d/%3d'%(T[y,x].mean(),A[y,x].mean(),C[y,x].mean()) for x in range(931,946,2)))
gA=A.mean(2); gC=C.mean(2)
m=(g<60)&((gC-gA)>3); yy,xx=np.nonzero(m)
for x,y in zip(xx,yy): print(x,y,'T',T[y,x],'A',A[y,x],'C',C[y,x])
