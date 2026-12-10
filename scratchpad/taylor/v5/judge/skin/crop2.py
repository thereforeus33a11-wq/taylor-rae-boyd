import sys
from PIL import Image, ImageDraw
# ticks on border only
src,x0,y0,x1,y1,s,out,grid=sys.argv[1:9]
x0,y0,x1,y1,s,grid=int(x0),int(y0),int(x1),int(y1),float(s),int(grid)
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.NEAREST if s>=3 else Image.LANCZOS)
W,H=im.width+40,im.height+20
c=Image.new('RGB',(W,H),(255,255,255)); c.paste(im,(40,20))
d=ImageDraw.Draw(c)
for gx in range((x0//grid+1)*grid,x1,grid):
    X=40+(gx-x0)*s; d.line([(X,12),(X,20)],fill=(255,0,0)); d.text((X-8,0),str(gx),fill=(0,0,0))
for gy in range((y0//grid+1)*grid,y1,grid):
    Y=20+(gy-y0)*s; d.line([(32,Y),(40,Y)],fill=(255,0,0)); d.text((0,Y-5),str(gy),fill=(0,0,0))
c.save(out)
