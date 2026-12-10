import sys
from PIL import Image, ImageDraw, ImageFont
# usage: grid.py src x0 y0 x1 y1 scale step out
src,x0,y0,x1,y1,scale,step,out=sys.argv[1:9]
x0,y0,x1,y1,step=map(int,(x0,y0,x1,y1,step)); scale=float(scale)
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((int(im.width*scale),int(im.height*scale)),Image.LANCZOS)
d=ImageDraw.Draw(im)
try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
except: f=ImageFont.load_default()
for y in range((y0//step+1)*step, y1, step):
    yy=(y-y0)*scale
    d.line([(0,yy),(im.width,yy)],fill=(255,0,255) if y%(step*5)==0 else (0,200,0),width=1)
    d.text((2,yy-15),str(y),fill=(255,0,255),font=f)
for x in range((x0//step+1)*step, x1, step):
    xx=(x-x0)*scale
    d.line([(xx,0),(xx,im.height)],fill=(255,0,255) if x%(step*5)==0 else (0,200,0),width=1)
    d.text((xx+2,2),str(x),fill=(0,0,255),font=f)
im.save(out)
print(im.size)
