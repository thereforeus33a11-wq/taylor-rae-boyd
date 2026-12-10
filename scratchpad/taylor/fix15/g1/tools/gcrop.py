# gcrop.py <src> <x0> <y0> <x1> <y1> <scale> <out> [grid step] [marks "x,y;x,y"]
# crop in page coords, upscale, draw labelled grid in page coords
import sys
from PIL import Image, ImageDraw, ImageFont
src,x0,y0,x1,y1,sc,out=sys.argv[1],*map(int,sys.argv[2:6]),float(sys.argv[6]),sys.argv[7]
step=int(sys.argv[8]) if len(sys.argv)>8 else 50
marks=sys.argv[9] if len(sys.argv)>9 else ''
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
d=ImageDraw.Draw(im)
try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
except: f=ImageFont.load_default()
gx=(x0//step+1)*step
while gx<x1:
    X=(gx-x0)*sc; d.line([(X,0),(X,im.height)],fill=(0,255,0) if gx%(step*2)==0 else (0,160,255),width=1)
    d.text((X+2,2),str(gx),fill=(0,0,0),font=f); d.text((X+2,im.height-14),str(gx),fill=(0,0,0),font=f); gx+=step
gy=(y0//step+1)*step
while gy<y1:
    Y=(gy-y0)*sc; d.line([(0,Y),(im.width,Y)],fill=(0,255,0) if gy%(step*2)==0 else (0,160,255),width=1)
    d.text((2,Y+1),str(gy),fill=(0,0,0),font=f); d.text((im.width-40,Y+1),str(gy),fill=(0,0,0),font=f); gy+=step
for m in [m for m in marks.split(';') if m]:
    x,y=map(float,m.split(',')); X=(x-x0)*sc; Y=(y-y0)*sc
    d.ellipse([X-5,Y-5,X+5,Y+5],outline=(255,0,255),width=2)
im.save(out); print(im.size)
