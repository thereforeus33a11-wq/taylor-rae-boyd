#!/usr/bin/env python3
"""crop.py OUT x0 y0 x1 y1 scale [labels:path ...]  -> side-by-side nearest-neighbour crops with labels and a grid tick every 10 px."""
import sys
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
P={'v14c':T+'fix14/front/clothed_v14.png','v14b':T+'fix14/front/bare_v14.png',
   'v17c':T+'fix16/face17/final/clothed_v17face.png','v17b':T+'fix16/face17/final/bare_v17face.png',
   'v15c':T+'fix15/front_face/clothed_v15face.png','v15b':T+'fix15/front_face/bare_v15face.png',
   'v15c2':T+'fix15/front_face/clothed_v15face_r2.png','v15b2':T+'fix15/front_face/bare_v15face_r2.png'}
out=sys.argv[1]; x0,y0,x1,y1,s=[int(v) for v in sys.argv[2:7]]; keys=sys.argv[7:]
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
except Exception: F=ImageFont.load_default()
tiles=[]
for k in keys:
    im=Image.open(P.get(k,k)).convert('RGB').crop((x0,y0,x1,y1))
    im=im.resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
    t=Image.new('RGB',(im.width,im.height+40),'white'); t.paste(im,(0,40))
    d=ImageDraw.Draw(t); d.text((4,2),f'{k}  x{x0}-{x1} y{y0}-{y1} @{s}x',fill='black',font=F)
    # ticks every 10 px
    for xx in range((x0//10+1)*10,x1,10):
        X=(xx-x0)*s; d.line([(X,26),(X,40)],fill='red' if xx%50==0 else 'gray')
        if xx%50==0: d.text((X+2,22),str(xx),fill='red',font=ImageFont.load_default())
    tiles.append(t)
W=sum(t.width for t in tiles)+8*(len(tiles)-1); H=max(t.height for t in tiles)
o=Image.new('RGB',(W,H),'white'); x=0
for t in tiles:
    o.paste(t,(x,0)); x+=t.width+8
# left ticks
o.save(out); print(out,o.size)
