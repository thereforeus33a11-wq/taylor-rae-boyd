import numpy as np, cv2, sys
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
for nm,f,cl in [('bare','fix14/back/bare_v14a.png','fix14/back/work/bare_clean.png'),('clothed','fix14/back/clothed_v14a.png','fix14/back/work/clothed_clean.png')]:
  a=np.array(Image.open(S+'/'+f).convert('L')).astype(float)
  c=np.array(Image.open(S+'/'+cl).convert('L')).astype(float)
  dlt=c-a
  m=(dlt>8).astype(np.uint8)
  n,lab,st,cen=cv2.connectedComponentsWithStats(m,8)
  print(nm,'components',n-1)
  print('      '+' '.join('%5d'%x for x in range(580,1100,50)))
  for y in range(900,1300,50):
    row=[]
    for x in range(580,1100,50):
      sel=(cen[1:,0]>=x)&(cen[1:,0]<x+50)&(cen[1:,1]>=y)&(cen[1:,1]<y+50)
      row.append(sel.sum())
    print('%5d '%y+' '.join('%5d'%v for v in row))
