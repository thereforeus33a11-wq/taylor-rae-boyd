#!/usr/bin/env python3
"""softmap.py: per-tile ink edge width (qgate method) over the head for v17 and v14."""
import sys, json
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/front/tools')
import numpy as np
from PIL import Image
import qgate
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
imgs={'v17c':T+'fix16/face17/final/clothed_v17face.png','v17b':T+'fix16/face17/final/bare_v17face.png',
      'v14c':T+'fix14/front/clothed_v14.png','v14b':T+'fix14/front/bare_v14.png'}
m=np.array(Image.open(T+'fix16/face17/final/head_mask.png'))>0
S=40
res={}
for k,p in imgs.items():
    rgb=qgate.load_rgb(p)
    rows=[]
    for y0 in range(20,480,S):
        for x0 in range(610,1020,S):
            box=(x0,y0,x0+S,y0+S)
            if m[y0:y0+S,x0:x0+S].mean()<0.5: continue
            w,l,n=qgate.ink_edges(rgb,box=box,exclude_wedge=False)
            if len(w)<15: continue
            rows.append((x0,y0,len(w),float(np.median(w)),float(np.percentile(w,75)),float(np.median(l))))
    res[k]=rows
json.dump(res,open('softmap.json','w'))
for k in ('v17c','v17b'):
    print(k,'tiles with p75 edge width > 1.9 px or median ink luma > 30:')
    for r in res[k]:
        if r[4]>1.9 or r[5]>30: print('  box x%d-%d y%d-%d  n=%d med=%.2f p75=%.2f ink=%.1f'%(r[0],r[0]+S,r[1],r[1]+S,r[2],r[3],r[4],r[5]))
for k in ('v14c','v17c'):
    a=np.array([r[3] for r in res[k]]); b=np.array([r[4] for r in res[k]]); c=np.array([r[5] for r in res[k]])
    print(k,'tiles',len(a),'median of tile medians %.2f, max p75 %.2f, tiles p75>1.9: %d, median ink %.1f'%(np.median(a),b.max(),(b>1.9).sum(),np.median(c)))
