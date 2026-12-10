import sys; sys.path.insert(0,"/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/og_check")
import numpy as np, json
from dotsz import dotstats, summarize
jobs=[('p1 face R','9a2d88df-image.jpg',(2045,465,2155,530),dict(bgsize=15,sep=3,sigma=0.5)),
      ('p1 face L','9a2d88df-image.jpg',(1952,460,2015,510),dict(bgsize=15,sep=3,sigma=0.5)),]
for n,f,box,kw in jobs:
    d,A=dotstats(f,box,**kw); summarize(n,d)
    print(' skin frac',A['skin'].mean(),'valid',A['valid'].mean())
    json.dump([dict(x=float(o['x']),y=float(o['y']),diam=float(o['d'])) for o in d],open('face_%s.json'%n.replace(' ','_'),'w'))
