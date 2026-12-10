#!/usr/bin/env python3
"""crop.py OUT x0 y0 x1 y1 scale [which...]  -- side-by-side nearest-neighbour crops with labels and a pixel grid ruler.
which: v14c v14b v15c v15b v17c v17b r0c r0b (default v14c v17c v14b v17b)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
SRC={'v14c':T+'/fix14/front/clothed_v14.png','v14b':T+'/fix14/front/bare_v14.png',
 'v15c':T+'/fix15/front_face/clothed_v15face.png','v15b':T+'/fix15/front_face/bare_v15face.png',
 'v15c2':T+'/fix15/front_face/clothed_v15face_r2.png','v15b2':T+'/fix15/front_face/bare_v15face_r2.png',
 'v17c':T+'/fix16/face17/final/clothed_v17face.png','v17b':T+'/fix16/face17/final/bare_v17face.png',
 'r1c':T+'/fix16/face17/final/prev_r1/clothed_v17face.png','r1b':T+'/fix16/face17/final/prev_r1/bare_v17face.png',
 'r0c':T+'/fix16/face17/final/prev_r0/clothed_v17face.png','r0b':T+'/fix16/face17/final/prev_r0/bare_v17face.png'}
out=sys.argv[1]; x0,y0,x1,y1,s=map(int,sys.argv[2:7]); which=sys.argv[7:] or ['v14c','v17c','v14b','v17b']
try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
except: font=ImageFont.load_default()
tiles=[]
for w in which:
    im=Image.open(SRC[w]).convert('RGB').crop((x0,y0,x1,y1))
    im=im.resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
    d=ImageDraw.Draw(im)
    # ticks every 10 px
    for x in range(x0 - x0%10 + 10, x1, 10):
        X=(x-x0)*s; d.line([(X,0),(X,6 if x%50 else 14)],fill=(0,0,255))
        if x%50==0: d.text((X+2,14),str(x),fill=(0,0,255),font=font)
    for y in range(y0 - y0%10 + 10, y1, 10):
        Y=(y-y0)*s; d.line([(0,Y),(6 if y%50 else 14,Y)],fill=(0,0,255))
        if y%50==0: d.text((16,Y+2),str(y),fill=(0,0,255),font=font)
    tiles.append((w,im))
W=sum(t.width for _,t in tiles)+8*(len(tiles)-1); H=tiles[0][1].height+22
sheet=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(sheet); x=0
for w,t in tiles:
    sheet.paste(t,(x,22)); d.text((x+2,2),f'{w} {x0},{y0}-{x1},{y1} {s}x',fill='black',font=font); x+=t.width+8
sheet.save(out); print(out, sheet.size)
