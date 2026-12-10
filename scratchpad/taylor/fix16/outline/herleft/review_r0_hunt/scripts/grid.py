import sys, json, os
import numpy as np
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=S+'/fix16/outline/herleft'
OUT=H+'/review_r0_hunt/zoom'
cache={}
def load(k):
    if k not in cache:
        cache[k]=(np.array(Image.open(S+f'/fix14/herleft/{k}_v14.png').convert('RGB')),np.array(Image.open(H+f'/{k}_v16outline.png').convert('RGB')))
    return cache[k]
name=sys.argv[1]; items=json.loads(sys.argv[2]); R=int(sys.argv[3]) if len(sys.argv)>3 else 14; Z=int(sys.argv[4]) if len(sys.argv)>4 else 6
cols=int(sys.argv[5]) if len(sys.argv)>5 else 4
cw=2*R*Z*2+6; ch=2*R*Z+16
rows=(len(items)+cols-1)//cols
c=Image.new('RGB',(cols*(cw+8),rows*(ch+8)),'white'); d=ImageDraw.Draw(c)
for i,(lab,k,x,y) in enumerate(items):
    a,b=load(k)
    ox=(i%cols)*(cw+8); oy=(i//cols)*(ch+8)
    for j,arr in enumerate((a,b)):
        p=arr[y-R:y+R,x-R:x+R]
        c.paste(Image.fromarray(p).resize((2*R*Z,2*R*Z),Image.NEAREST),(ox+j*(2*R*Z+6),oy+16))
        # center cross
        cx=ox+j*(2*R*Z+6)+R*Z; cy=oy+16+R*Z
        d.line([(cx-3,oy+16),(cx+3,oy+16)],fill='red')
    d.text((ox+2,oy+2),f'{lab} {k[0]} ({x},{y}) v14|v16',fill='black')
c.save(f'{OUT}/{name}.png'); print(f'{OUT}/{name}.png')
