import sys
from PIL import Image, ImageDraw, ImageFont
# usage: grid.py src x0 y0 x1 y1 scale out [step]
src,x0,y0,x1,y1,sc,out=sys.argv[1:8]
x0,y0,x1,y1=map(int,(x0,y0,x1,y1)); sc=float(sc)
step=int(sys.argv[8]) if len(sys.argv)>8 else 20
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
d=ImageDraw.Draw(im)
for y in range((y0//step+1)*step,y1,step):
    yy=(y-y0)*sc; big=(y%(step*5)==0)
    d.line([(0,yy),(12 if not big else 30,yy)],fill=(255,0,255),width=1)
    if big: d.text((32,yy-6),str(y),fill=(255,0,255))
for x in range((x0//step+1)*step,x1,step):
    xx=(x-x0)*sc; big=(x%(step*5)==0)
    d.line([(xx,0),(xx,12 if not big else 30)],fill=(0,160,255),width=1)
    if big: d.text((xx+2,32),str(x),fill=(0,160,255))
im.save(out)
