#!/usr/bin/env python3
"""pair.py OUT scale  name:img:x0,y0,x1,y1 ...  -- nearest-neighbour crops of DIFFERENT boxes side by side, labelled."""
import sys
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
SRC={'v14c':T+'/fix14/front/clothed_v14.png','v14b':T+'/fix14/front/bare_v14.png',
 'v15c':T+'/fix15/front_face/clothed_v15face.png','v15c2':T+'/fix15/front_face/clothed_v15face_r2.png',
 'v17c':T+'/fix16/face17/final/clothed_v17face.png','v17b':T+'/fix16/face17/final/bare_v17face.png',
 'r1c':T+'/fix16/face17/final/prev_r1/clothed_v17face.png','r1b':T+'/fix16/face17/final/prev_r1/bare_v17face.png'}
out=sys.argv[1]; s=float(sys.argv[2]); tiles=[]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
for spec in sys.argv[3:]:
    name,box=spec.split(':',1)
    img,box=box.split('@') if '@' in box else (name,box)
    x0,y0,x1,y1=map(int,box.split(','))
    src=SRC.get(img,img)
    im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
    im=im.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.NEAREST if s>=2 else Image.LANCZOS)
    tiles.append((f'{name} {x0},{y0}-{x1},{y1} {s:g}x',im))
W=sum(t.width for _,t in tiles)+8*(len(tiles)-1); H=max(t.height for _,t in tiles)+22
sh=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(sh); x=0
for lab,t in tiles:
    sh.paste(t,(x,22)); d.text((x+2,3),lab,fill='black',font=font); x+=t.width+8
sh.save(out); print(out,sh.size)
