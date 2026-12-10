import numpy as np, sys
from PIL import Image, ImageDraw
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
HR=SCR+'/fix16/outline/herright'
kind=sys.argv[1]; pts=[tuple(map(int,p.split(','))) for p in sys.argv[2].split(';')]; out=sys.argv[3]
a=Image.open(f'{SCR}/fix14/herright/{kind}_v14.png').convert('RGB')
b=Image.open(f'{HR}/{kind}_v16outline.png').convert('RGB')
R=16; s=6; cw=2*R*s
cols=4
rows=(len(pts)+cols-1)//cols
W=cols*(2*cw+20); H=rows*(cw+16)
S=Image.new('RGB',(W,H),(255,255,255)); d=ImageDraw.Draw(S)
for i,(x,y) in enumerate(pts):
    r,c=divmod(i,cols)
    ox=c*(2*cw+20); oy=r*(cw+16)
    box=(x-R,y-R,x+R,y+R)
    S.paste(a.crop(box).resize((cw,cw),Image.NEAREST),(ox,oy+14))
    S.paste(b.crop(box).resize((cw,cw),Image.NEAREST),(ox+cw+4,oy+14))
    d.text((ox,oy),f'{x},{y} v14 | v16',fill=(0,0,0))
S.save(out)
