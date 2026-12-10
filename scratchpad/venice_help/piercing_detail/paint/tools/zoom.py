# zoom.py SRC x0 y0 x1 y1 Z OUT : nearest-neighbour zoom with a 1-px grid every pixel (faint) and every 5 px (strong), coordinate labels
import sys
from PIL import Image, ImageDraw, ImageFont
src,x0,y0,x1,y1,Z,out=sys.argv[1],*map(int,sys.argv[2:7]),sys.argv[7]
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
w,h=im.size; big=im.resize((w*Z,h*Z),Image.NEAREST)
M=30; S=Image.new('RGB',(w*Z+M,h*Z+M),(20,20,24)); S.paste(big,(M,M)); d=ImageDraw.Draw(S)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10)
for i in range(w+1):
    x=M+i*Z; c=(0,200,255) if (x0+i)%5==0 else (70,70,80)
    if Z>=8 or (x0+i)%5==0: d.line((x,M,x,M+h*Z),fill=c,width=1)
    if (x0+i)%5==0: d.text((x+1,2),str(x0+i),fill=(200,200,200),font=f)
for j in range(h+1):
    y=M+j*Z; c=(0,200,255) if (y0+j)%5==0 else (70,70,80)
    if Z>=8 or (y0+j)%5==0: d.line((M,y,M+w*Z,y),fill=c,width=1)
    if (y0+j)%5==0: d.text((1,y+1),str(y0+j),fill=(200,200,200),font=f)
S.save(out)
