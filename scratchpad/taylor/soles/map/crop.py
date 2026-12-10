import sys
from PIL import Image, ImageDraw, ImageFont
src, x0,y0,x1,y1, scale, out = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6]), sys.argv[7]
step = int(sys.argv[8]) if len(sys.argv)>8 else 20
im = Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
W,H = int((x1-x0)*scale), int((y1-y0)*scale)
im = im.resize((W,H), Image.LANCZOS)
pad=40
c = Image.new('RGB',(W+pad,H+pad),(255,255,255))
c.paste(im,(pad,pad))
d = ImageDraw.Draw(c)
for x in range((x0//step+1)*step, x1, step):
    X = pad+int((x-x0)*scale)
    major = x % (step*5)==0
    d.line([(X,pad),(X,pad+H)], fill=(0,255,255) if major else (0,160,160), width=1)
    if major: d.text((X-12,5),str(x),fill=(0,0,0))
for y in range((y0//step+1)*step, y1, step):
    Y = pad+int((y-y0)*scale)
    major = y % (step*5)==0
    d.line([(pad,Y),(pad+W,Y)], fill=(255,0,255) if major else (160,0,160), width=1)
    if major: d.text((0,Y-5),str(y),fill=(0,0,0))
c.save(out)
