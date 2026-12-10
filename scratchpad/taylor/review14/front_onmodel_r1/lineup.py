import numpy as np
from PIL import Image, ImageDraw, ImageOps
import sys
out=sys.argv[1]; kind=sys.argv[2]
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
views=[(B+'fix14/front/%s_v14a.png'%kind,10,2415 if kind=='clothed' else 2415,False),
       (B+'fix14/back/%s_v14a.png'%kind,26,2436,True),
       (B+'fix14/herright/%s_v14a.png'%kind,21,2402,False),
       (B+'fix13/herleft/%s_v13.png'%kind,20,2403,False),
       (B+'fix13/front/%s_v13.png'%kind,10,2415,False)]
H=1100
tiles=[]
for f,c,s,flip in views:
    im=Image.open(f).convert('RGB')
    if flip: im=ImageOps.mirror(im)
    sc=H/(s-c)
    im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
    top=int(c*sc)
    im=im.crop((0,top-20,im.width,top+H+20))
    tiles.append(im)
W=sum(t.width for t in tiles)
P=Image.new('RGB',(W,H+40),'white'); x=0
for t in tiles: P.paste(t,(x,0)); x+=t.width
d=ImageDraw.Draw(P)
for fr in [0.1,0.2,0.3,0.4,0.45,0.5,0.55,0.6,0.7,0.8,0.9]:
    y=20+int(fr*H); d.line([(0,y),(W,y)],fill=(255,0,0) if fr in (0.5,) else (0,150,255))
    d.text((2,y-10),str(fr),fill='black')
P.save(out)
