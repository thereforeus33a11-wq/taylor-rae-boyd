import sys
from PIL import Image, ImageDraw
src,x0,y0,x1,y1,s,out=sys.argv[1],*map(int,sys.argv[2:7]),sys.argv[7]
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
d=ImageDraw.Draw(im)
for x in range(x0 - x0%5 + 5, x1, 5):
    c=(0,255,0) if x%10==0 else (0,110,0); d.line([((x-x0)*s,0),((x-x0)*s,im.size[1])],fill=c,width=1)
    if x%10==0: d.text(((x-x0)*s+2,2),str(x),fill=(0,255,0))
for y in range(y0 - y0%5 + 5, y1, 5):
    c=(0,200,255) if y%10==0 else (0,90,120); d.line([(0,(y-y0)*s),(im.size[0],(y-y0)*s)],fill=c,width=1)
    if y%10==0: d.text((2,(y-y0)*s+2),str(y),fill=(0,200,255))
im.save(out)
