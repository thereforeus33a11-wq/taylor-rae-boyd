from PIL import Image; import numpy as np
C=Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/FRONT_v5.png').convert('RGB')
U=Image.open('/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/af7a4a11-image.png').convert('RGB')
c=np.array(C).astype(float)
def ink(a): return (a.sum(2)<200).astype(float)
ci=ink(c)
regions={'head':(80,560,550,1150),'torso':(560,1100,450,1250),'thighs':(1100,1700,500,1150),'shins':(1700,2300,500,1150),'arms':(900,1250,300,1400)}
for s in [1.013]:
  W,H=int(round(1664*s)),int(round(2496*s))
  ui=ink(np.array(U.resize((W,H),Image.BILINEAR)).astype(float))
  for name,(y0,y1,x0,x1) in regions.items():
    best=None
    for dx in range(-30,40,1):
      for dy in range(-30,40,1):
        a=ci[y0:y1,x0:x1]
        b=ui[y0-dy:y1-dy,x0-dx:x1-dx]
        sc=(a*b).sum()/np.sqrt(a.sum()*b.sum()+1e-9)
        if best is None or sc>best[0]: best=(sc,dx,dy)
    print(name,best)
