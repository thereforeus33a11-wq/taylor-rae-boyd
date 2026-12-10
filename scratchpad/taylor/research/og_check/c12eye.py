import sys; sys.path.insert(0,"/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/og_check")
import numpy as np, json
from dotsz import dotstats, summarize
for sep in (5,9):
    d,A=dotstats('f0e82b9e-image.png',(1700,3990,2420,4322),win=24,bgsize=51,sep=sep); summarize('p3 eye sep%d'%sep,d)
json.dump([dict(x=float(o['x']),y=float(o['y']),diam=float(o['d'])) for o in d],open('face_p3_eye2.json','w'))
d,A=dotstats('9a2d88df-image.jpg',(450,1770,850,1950),win=20,bgsize=31,sep=5); summarize('p1 crescent L win20',d)
d,A=dotstats('9a2d88df-image.jpg',(2045,465,2155,530),win=10,bgsize=15,sep=3,sigma=0.5); summarize('p1 face R win10',d)
