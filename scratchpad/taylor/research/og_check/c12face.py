import sys; sys.path.insert(0,"/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/og_check")
import numpy as np, json
from dotsz import dotstats, summarize
jobs=[('p1 face L','9a2d88df-image.jpg',(2005,575,2075,640),dict(bgsize=15,sep=3)),
      ('p1 face R','9a2d88df-image.jpg',(2140,570,2200,640),dict(bgsize=15,sep=3)),
      ('p3 eye','f0e82b9e-image.png',(1700,3990,2420,4322),dict(bgsize=31,sep=5)),
      ('p2 face L','33a7fbe2-image.jpg',(545,190,640,255),dict(bgsize=9,sep=3,sigma=0.4)),
      ('p2 face R','33a7fbe2-image.jpg',(645,195,715,255),dict(bgsize=9,sep=3,sigma=0.4)),
      ('p1 crescent (sigma .4 ref)','9a2d88df-image.jpg',(450,1770,850,1950),dict(bgsize=31,sep=5)),]
for n,f,box,kw in jobs:
    d,A=dotstats(f,box,**kw); summarize(n,d)
    json.dump([dict(x=float(o['x']),y=float(o['y']),diam=float(o['d'])) for o in d],open('face_%s.json'%n.replace(' ','_'),'w'))
