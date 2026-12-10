import sys
from PIL import Image, ImageDraw, ImageFont
# usage: grid.py src x0 y0 x1 y1 scale out [step]
src,x0,y0,x1,y1,sc,out=sys.argv[1:8]; step=int(sys.argv[8]) if len(sys.argv)>8 else 20
x0,y0,x1,y1=map(int,(x0,y0,x1,y1)); sc=float(sc)
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((int((x1-x0)*sc),int((y1-y0)*sc)),Image.LANCZOS)
d=ImageDraw.Draw(im)
for y in range((y0//step+1)*step,y1,step):
    yy=(y-y0)*sc; big=(y%(step*5)==0)
    d.line([(0,yy),(im.size[0] if big else 12,yy)],fill=(255,0,255) if big else (255,0,255),width=1)
    if big: d.text((2,yy+1),str(y),fill=(255,0,255))
for x in range((x0//step+1)*step,x1,step):
    xx=(x-x0)*sc; big=(x%(step*5)==0)
    d.line([(xx,0),(xx,im.size[1] if big else 12)],fill=(0,160,255),width=1)
    if big: d.text((xx+1,2),str(x),fill=(0,160,255))
im.save(out)
