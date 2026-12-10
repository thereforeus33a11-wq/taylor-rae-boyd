# ruler crop: rc.py img x0 y0 x1 y1 scale out [step] [hlines y,y..] [vlines x,x..]
import sys
from PIL import Image, ImageDraw, ImageFont
p,x0,y0,x1,y1,s,out=sys.argv[1:8]
x0,y0,x1,y1=map(int,(x0,y0,x1,y1)); s=float(s)
step=int(sys.argv[8]) if len(sys.argv)>8 else 10
hl=[float(v) for v in sys.argv[9].split(',')] if len(sys.argv)>9 and sys.argv[9] else []
vl=[float(v) for v in sys.argv[10].split(',')] if len(sys.argv)>10 and sys.argv[10] else []
im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS if s<1 else Image.NEAREST)
M=60
o=Image.new('RGB',(im.width+M,im.height+M//2),'white'); o.paste(im,(M,M//2))
d=ImageDraw.Draw(o)
try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
except: f=ImageFont.load_default()
for y in range((y0//step)*step,y1+1,step):
    if y<y0: continue
    Y=M//2+(y-y0)*s
    big=(y%(step*5)==0)
    d.line([(M-(14 if big else 6),Y),(M,Y)],fill='black')
    if big: d.text((2,Y-7),str(y),fill='black',font=f)
for x in range((x0//step)*step,x1+1,step):
    if x<x0: continue
    X=M+(x-x0)*s
    big=(x%(step*5)==0)
    d.line([(X,M//2-(10 if big else 4)),(X,M//2)],fill='black')
    if big: d.text((X+2,2),str(x),fill='black',font=f)
for y in hl:
    Y=M//2+(y-y0)*s; d.line([(M,Y),(o.width,Y)],fill=(255,0,255),width=1)
for x in vl:
    X=M+(x-x0)*s; d.line([(X,M//2),(X,o.height)],fill=(0,200,255),width=1)
o.save(out)
