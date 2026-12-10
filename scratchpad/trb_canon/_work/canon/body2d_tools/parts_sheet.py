import json, numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d'
V=S+'/verify_art'
r=json.load(open(S+'/app/rig/rig.json')); L=r['layers']; IW,IH=L['frame']; T=L['tile']
at=[np.array(Image.open(S+'/app/rig/'+a['file']).convert('RGBA')) for a in L['atlases']]
def part_img(n):
    out=np.zeros((IH,IW,4),np.uint8)
    for a,ax,ay,fx,fy in L['parts'][n]['tiles']:
        w=min(T,IW-fx); h=min(T,IH-fy)
        out[fy:fy+h,fx:fx+w]=at[a][ay:ay+h,ax:ax+w]
    return out
import os; os.makedirs(V+'/parts',exist_ok=True)
for n,p in L['parts'].items():
    if p.get('slot') or not p.get('tiles'): continue
    im=part_img(n)
    x0,y0,x1,y1=p['bbox']
    crop=im[y0:y1,x0:x1]
    # magenta bg
    bgc=np.array([255,0,255],float)
    a=crop[...,3:4]/255.
    c=(crop[...,:3]*a+bgc*(1-a)).astype(np.uint8)
    Image.fromarray(c).save(f'{V}/parts/{n}.png')
    Image.fromarray(crop).save(f'{V}/parts/{n}_rgba.png')
    # check bbox matches alpha extent
    ys,xs=np.nonzero(im[...,3])
    print(n,'bbox',p['bbox'],'alpha extent',[xs.min(),ys.min(),xs.max()+1,ys.max()+1] if len(xs) else None, 'opaque px',(im[...,3]==255).sum(),'partial',((im[...,3]>0)&(im[...,3]<255)).sum())
