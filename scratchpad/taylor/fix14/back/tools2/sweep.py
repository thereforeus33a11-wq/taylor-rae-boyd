# 3x sweep tiles with rulers (ticks every 50 px), nearest-neighbour upscale.
import sys, numpy as np
from PIL import Image, ImageDraw
src,out,x0,y0,x1,y1=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7])
s=3; M=28
im=Image.open(src).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
W,H=im.size
c=Image.new('RGB',(W+M,H+M),(255,255,255)); c.paste(im,(M,M)); d=ImageDraw.Draw(c)
for x in range((x0//50+1)*50,x1,50):
    X=M+(x-x0)*s; d.line([(X,M-8),(X,M)],fill=(255,0,0)); d.text((X+2,2),str(x),fill=(200,0,0))
for y in range((y0//50+1)*50,y1,50):
    Y=M+(y-y0)*s; d.line([(M-8,Y),(M,Y)],fill=(255,0,0)); d.text((0,Y+2),str(y),fill=(200,0,0))
c.save(out)
