import sys
from PIL import Image, ImageDraw
src,x0,y0,x1,y1,sc,out=sys.argv[1],*map(int,sys.argv[2:7]),sys.argv[7]
step=int(sys.argv[8]) if len(sys.argv)>8 else 10
im=Image.open(src).convert('RGB')
c=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST if sc>=3 else Image.LANCZOS)
d=ImageDraw.Draw(c)
for y in range((y0//step+1)*step,y1,step):
    yy=(y-y0)*sc; d.line([(0,yy),(8,yy)],fill=(0,255,0)); d.text((10,yy-5),str(y),fill=(0,255,0))
for x in range((x0//step+1)*step,x1,step*2):
    xx=(x-x0)*sc; d.line([(xx,0),(xx,8)],fill=(0,255,0)); d.text((xx+2,10),str(x),fill=(0,255,0))
c.save(out)
