from PIL import Image; import numpy as np
C=Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/FRONT_v5.png').convert('RGB')
U=Image.open('/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/af7a4a11-image.png').convert('RGB')
c=np.array(C).astype(float); u=np.array(U).astype(float)
def ink(a): return (a.sum(2)<200).astype(float)
ci=ink(c)
best=None
for s in [1.010,1.012,1.013,1.014,1.016,1.019]:
  W,H=int(round(1664*s)),int(round(2496*s))
  ui=ink(np.array(U.resize((W,H),Image.BILINEAR)).astype(float))
  for dx in range(-4,24,2):
    for dy in range(0,24,2):
      # region of legs y 1300-2300 compare
      y0,y1,x0,x1=1100,2300,400,1300
      a=ci[y0:y1,x0:x1]
      b=ui[y0-dy:y1-dy,x0-dx:x1-dx]
      sc=(a*b).sum()/np.sqrt(a.sum()*b.sum())
      if best is None or sc>best[0]: best=(sc,s,dx,dy)
print(best)
