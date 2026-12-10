import sys; sys.path.insert(0,"/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/og_check")
import numpy as np, json
from fk3 import analyse
jobs=[('p1 belly','9a2d88df-image.jpg',(1600,970,1870,1230)),
      ('p1 thighs','9a2d88df-image.jpg',(1470,1330,2000,1600)),
      ('p1 arm','9a2d88df-image.jpg',(2150,860,2260,1150)),
      ('p1 mid-panel thigh backs','9a2d88df-image.jpg',(350,2250,1500,2800)),
      ('p3 abs','f0e82b9e-image.png',(1400,270,2330,1100)),
      ('p3 lowback','f0e82b9e-image.png',(200,780,1100,1100)),
      ('p3 sitting legs','f0e82b9e-image.png',(330,3170,1670,4000)),
      ('p1 crescent L ref','9a2d88df-image.jpg',(450,1770,850,1950)),
      ('p1 sideback cloud','9a2d88df-image.jpg',(620,3280,1000,3700)),
]
for n,f,box in jobs:
    A=analyse(f,box); my,mx=A['mins']
    v=A['valid']; cnt=len(my)
    print('%-26s valid %7d px  minima %4d  per2500 %.2f  coverage %.2f%%'%(n,v.sum(),cnt,cnt/max(v.sum(),1)*2500,A['good'][v].mean()*100))
    json.dump([dict(x=float(x),y=float(y),diam=4) for y,x in zip(my,mx)],open('neg_%s.json'%n.replace(' ','_'),'w'))
