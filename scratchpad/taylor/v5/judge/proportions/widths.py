from PIL import Image; import numpy as np
c=np.array(Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/FRONT_v5.png').convert('RGB')).astype(int)
u=np.array(Image.open('U_reg.png')).astype(int)
def ink(a): return a.sum(2)<230
def runs(row):
  # return list of ink run centers
  idx=np.where(row)[0]
  if len(idx)==0: return []
  out=[];s=idx[0];p=idx[0]
  for i in idx[1:]:
    if i!=p+1: out.append((s,p)); s=i
    p=i
  out.append((s,p)); return out
import sys
rows=[int(v) for v in sys.argv[1].split(',')]
x0,x1=int(sys.argv[2]),int(sys.argv[3])
for y in rows:
  for n,a in [('C',c),('U',u)]:
    r=runs(ink(a)[y,x0:x1])
    print(n,y,[(s+x0,e+x0) for s,e in r if e-s>=2])
