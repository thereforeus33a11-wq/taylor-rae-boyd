import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
O=S+'/venice_help/turnaround/final/'; F=S+'/chest_flat/final/'
def L(p):
    x=np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
    return 0.299*x[...,0]+0.587*x[...,1]+0.114*x[...,2]
for v,cx in [('front',840),('back',830)]:
  a=L(O+f'clothed_{v}.png'); b=L(F+f'clothed_{v}.png')
  print(v)
  for y in range(640,861,10):
    res=[]
    for l in (a,b):
        row=l[y]
        # from center outward, find first run of >=3 px with lum>90
        def edge(direction):
            x=cx
            while 0<x<1663:
                if row[x]>90 and row[x+direction]>90 and row[x+2*direction]>90: return x
                x+=direction
            return -1
        res.append((edge(-1),edge(1)))
    (la,ra),(lb,rb)=res
    print(y, f'before {la}-{ra} w{ra-la}', f'after {lb}-{rb} w{rb-lb}')
