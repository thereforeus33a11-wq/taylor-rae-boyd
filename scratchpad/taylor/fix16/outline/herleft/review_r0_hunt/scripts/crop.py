import sys, os, json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=S+'/fix16/outline/herleft'
OUT=H+'/review_r0_hunt/zoom'
os.makedirs(OUT,exist_ok=True)
cache={}
def load(k):
    if k not in cache:
        a=np.array(Image.open(S+f'/fix14/herleft/{k}_v14.png').convert('RGB'))
        b=np.array(Image.open(H+f'/{k}_v16outline.png').convert('RGB'))
        m=np.array(Image.open(H+f'/{k}_outline_change_mask.png'))>0
        cache[k]=(a,b,m)
    return cache[k]
def stretch(arr):
    f=arr.astype(float); lo=np.percentile(f,2); hi=np.percentile(f,98)
    return np.clip((f-lo)/(hi-lo+1e-6)*255,0,255).astype(np.uint8)
def crop(name,k,x0,y0,x1,y1,z=4,extra=None):
    a,b,m=load(k)
    pa=a[y0:y1,x0:x1]; pb=b[y0:y1,x0:x1]
    panels=[pa,pb]
    if extra=='stretch':
        panels.append(stretch(pb))
    elif extra=='mask':
        e=m ^ ndi.binary_erosion(m)
        pm=pb.copy(); pm[e[y0:y1,x0:x1]]=[255,0,255]; panels.append(pm)
    W=(x1-x0)*z; Hh=(y1-y0)*z
    c=Image.new('RGB',(W*len(panels)+4*(len(panels)-1),Hh+16),'white')
    for i,p in enumerate(panels):
        c.paste(Image.fromarray(p).resize((W,Hh),Image.NEAREST),(i*(W+4),16))
    d=ImageDraw.Draw(c)
    d.text((3,2),f'{name} {k} x{x0}-{x1} y{y0}-{y1} {z}x | v14 | v16'+(' | '+extra if extra else '')+' ; ticks 10px',fill='black')
    for i in range(len(panels)):
        for t in range(0,x1-x0,10):
            xx=i*(W+4)+t*z; d.line([(xx,16),(xx,22)],fill='red')
        for t in range(0,y1-y0,10):
            d.line([(i*(W+4),16+t*z),(i*(W+4)+6,16+t*z)],fill='red')
    fn=f'{OUT}/{name}.png'; c.save(fn); return fn
if __name__=='__main__':
    jobs=json.loads(sys.argv[1])
    for j in jobs:
        print(crop(*j))
