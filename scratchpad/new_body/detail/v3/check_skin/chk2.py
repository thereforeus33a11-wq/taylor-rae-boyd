import numpy as np
from PIL import Image
from scipy import ndimage as ndi
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
T=np.array(Image.open(B+'tall5/T5.png').convert('RGB')).astype(int)
A=np.array(Image.open(B+'detail/cand_A.png').convert('RGB')).astype(int)
C=np.array(Image.open(B+'detail/v3/cand_A3.png').convert('RGB')).astype(int)
g=T.mean(2); gA=A.mean(2); gC=C.mean(2)
dTA=np.abs(A-T).max(2); dTC=np.abs(C-T).max(2); dAC=np.abs(C-A).max(2)
for th in (40,60,90):
  m=g<th
  print(th,'A vs T',(dTA[m]>0).sum(),' A3 vs T',(dTC[m]>0).sum(),' A3 vs A',(dAC[m]>0).sum())
# new changes vs A in dark (T5 gray<60): lightened or darkened?
m=(g<60)&(dAC>0)
print('A3 vs A on T5<60: lightened', ((gC-gA)[m]>0).sum(), 'darkened',((gC-gA)[m]<0).sum(), 'max lighten', (gC-gA)[m].max())
yy,xx=np.nonzero(m&((gC-gA)>3)); 
if len(yy): print(' lighten coords bbox',xx.min(),xx.max(),yy.min(),yy.max(), len(yy))
# where does A3 differ from T5 in near-black but A3 equals A? (inherited)
# Clothes: tee/jeans: find areas with T5 low sat & mid gray etc.  Check region boxes
H,W=g.shape; YY,XX=np.mgrid[0:H,0:W]
def box(x0,y0,x1,y1): return (XX>=x0)&(XX<x1)&(YY>=y0)&(YY<y1)
# low-sat in T5 changed vs A
sat=T.max(2)-T.min(2)
m=(sat<20)&(dAC>0)
print('A3 vs A changed where T5 sat<20:', m.sum())
lab,n=ndi.label(m)
import collections
sl=ndi.find_objects(lab); sizes=ndi.sum(m,lab,range(1,n+1))
order=np.argsort(-sizes)[:20]
for i in order: s=sl[i]; print('  size',int(sizes[i]),'x',s[1].start,s[1].stop,'y',s[0].start,s[0].stop)
