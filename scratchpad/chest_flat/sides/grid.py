from PIL import Image, ImageDraw
import sys
src, x0,y0,x1,y1, sc, out = sys.argv[1], *map(int,sys.argv[2:6]), int(sys.argv[6]), sys.argv[7]
im=Image.open(src).crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.LANCZOS)
d=ImageDraw.Draw(im)
step=20
for x in range((x0//step+1)*step, x1, step):
    X=(x-x0)*sc; d.line([(X,0),(X,im.height)],fill=(0,160,255) if x%100 else (0,0,255),width=1); d.text((X+2,2),str(x),fill=(0,0,255))
for y in range((y0//step+1)*step, y1, step):
    Y=(y-y0)*sc; d.line([(0,Y),(im.width,Y)],fill=(255,120,0) if y%100 else (255,0,0),width=1); d.text((2,Y+2),str(y),fill=(255,0,0))
im.save(out)
