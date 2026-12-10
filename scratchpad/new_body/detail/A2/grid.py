import sys
from PIL import Image, ImageDraw
x0,y0,x1,y1,sc=map(int,sys.argv[1:6]); name=sys.argv[6]; src=sys.argv[7]; pts=eval(sys.argv[8]) if len(sys.argv)>8 else []
im=Image.open('../'+src).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.LANCZOS)
d=ImageDraw.Draw(im)
for gx in range((x0//20+1)*20,x1,20):
    X=(gx-x0)*sc; d.line([(X,0),(X,im.size[1])],fill=(0,160,255) if gx%100 else (255,255,0),width=1)
    if gx%100==0: d.text((X+2,2),str(gx),fill=(255,255,0))
for gy in range((y0//20+1)*20,y1,20):
    Y=(gy-y0)*sc; d.line([(0,Y),(im.size[0],Y)],fill=(0,160,255) if gy%100 else (255,255,0),width=1)
    if gy%100==0: d.text((2,Y+2),str(gy),fill=(255,255,0))
for (px,py) in pts:
    X,Y=(px-x0)*sc,(py-y0)*sc; d.ellipse([X-4,Y-4,X+4,Y+4],outline=(0,255,0),width=2)
im.save('view/'+name)
