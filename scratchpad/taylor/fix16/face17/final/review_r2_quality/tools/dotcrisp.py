#!/usr/bin/env python3
"""dotcrisp.py: per-dot crispness (peak |Laplacian| / peak contrast), area, colour, for v14 and v17 (qgate's detector)."""
import sys, json
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/front/tools')
import numpy as np, cv2, qgate
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
out={}
for name,p in [('v14c',T+'fix14/front/clothed_v14.png'),('v17c',T+'fix16/face17/final/clothed_v17face.png'),
               ('v17b',T+'fix16/face17/final/bare_v17face.png'),('r1c',T+'fix16/face17/final/prev_r1/clothed_v17face.png')]:
    rgb=qgate.load_rgb(p); Y=qgate.luma(rgb).astype(np.float32)
    lap=np.abs(cv2.Laplacian(Y,cv2.CV_32F,ksize=1))
    fr=qgate.freckles(rgb); rows=[]
    for d in fr['dots']:
        x,y=int(round(d['x'])),int(round(d['y']))
        L=lap[y-2:y+3,x-2:x+3].max()
        col=rgb[y-1:y+2,x-1:x+2].reshape(-1,3); c=col[np.argmin(qgate.luma(col))]
        rows.append(dict(x=d['x'],y=d['y'],area=d['area'],peak=d['peak'],crisp=float(L/max(d['peak'],1)),col=c.tolist()))
    cr=np.array([r['crisp'] for r in rows]); ar=np.array([r['area'] for r in rows]); pk=np.array([r['peak'] for r in rows])
    cols=np.array([r['col'] for r in rows])
    print(f"{name}: n={len(rows)} crisp med {np.median(cr):.2f} p25 {np.percentile(cr,25):.2f}  area med {np.median(ar):.1f} p90 {np.percentile(ar,90):.0f}  peak med {np.median(pk):.1f}  darkest-px colour med {np.median(cols,0).round()}")
    out[name]=rows
json.dump(out,open('dotcrisp.json','w'))
