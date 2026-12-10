# multi.py kind name sc "cx,cy,w,h;..."  -> grid of v14|v16 pairs, cell centered at (cx,cy)
import sys
from PIL import Image, ImageDraw
import numpy as np
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
OUT=SCR+'/fix16/outline/front/review_r0_hunt/tiles/'
kind=sys.argv[1]; nm=sys.argv[2]; sc=int(sys.argv[3]); boxes=[list(map(int,b.split(','))) for b in sys.argv[4].split(';')]
A=Image.open(f'{SCR}/fix14/front/{kind}_v14.png').convert('RGB'); B=Image.open(f'{SCR}/fix16/outline/front/{kind}_v16outline.png').convert('RGB')
cells=[]
for (cx,cy,w,h) in boxes:
    box=(cx-w//2,cy-h//2,cx-w//2+w,cy-h//2+h)
    a=A.crop(box).resize((w*sc,h*sc),Image.NEAREST); b=B.crop(box).resize((w*sc,h*sc),Image.NEAREST)
    C=Image.new('RGB',(w*sc*2+4,h*sc+14),'white'); C.paste(a,(0,14)); C.paste(b,(w*sc+4,14))
    D=ImageDraw.Draw(C); D.text((2,1),f'v14 {box}',fill='black'); D.text((w*sc+6,1),'v16',fill='black')
    # center crosshair ticks on border
    for off in (0,w*sc+4):
        D.line([(off+(w//2)*sc,14),(off+(w//2)*sc,18)],fill=(255,0,0)); D.line([(off,14+(h//2)*sc),(off+4,14+(h//2)*sc)],fill=(255,0,0))
    cells.append(C)
cols=int(sys.argv[5]) if len(sys.argv)>5 else 2
rows=(len(cells)+cols-1)//cols
cw=max(c.width for c in cells); ch=max(c.height for c in cells)
S=Image.new('RGB',(cols*(cw+10),rows*(ch+10)),(230,230,230))
for i,c in enumerate(cells): S.paste(c,((i%cols)*(cw+10),(i//cols)*(ch+10)))
S.save(OUT+nm); print(OUT+nm,S.size)
