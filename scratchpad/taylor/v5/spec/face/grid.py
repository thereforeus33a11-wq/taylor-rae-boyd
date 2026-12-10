import sys
from PIL import Image, ImageDraw, ImageFont
src, out, x0,y0,x1,y1 = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7])
s=float(sys.argv[7]); step=int(sys.argv[8])
im = Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
im = im.resize((int(im.width*s), int(im.height*s)), Image.LANCZOS)
d = ImageDraw.Draw(im)
for gx in range((x0//step+1)*step, x1, step):
    X=(gx-x0)*s; d.line([(X,0),(X,im.height)], fill=(0,255,0), width=1); d.text((X+2,2), str(gx), fill=(0,255,0))
for gy in range((y0//step+1)*step, y1, step):
    Y=(gy-y0)*s; d.line([(0,Y),(im.width,Y)], fill=(255,0,255), width=1); d.text((2,Y+2), str(gy), fill=(255,0,255))
im.save(out); print(out, im.size)
