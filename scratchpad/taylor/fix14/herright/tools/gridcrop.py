import sys, numpy as np
from PIL import Image, ImageDraw
# gridcrop.py out img x0 y0 x1 y1 scale step
out,p=sys.argv[1],sys.argv[2]; x0,y0,x1,y1,sc,st=map(int,sys.argv[3:9])
im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1)); im=im.resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
P=Image.new('RGB',(im.width+40,im.height+20),'white'); P.paste(im,(40,20)); d=ImageDraw.Draw(P)
for x in range((x0//st+1)*st,x1,st):
    X=40+(x-x0)*sc; d.line([(X,20),(X,P.height)],fill=(0,255,0) if x%(st*5) else (255,0,0)); d.text((X-10,2),str(x),fill='black')
for y in range((y0//st+1)*st,y1,st):
    Y=20+(y-y0)*sc; d.line([(40,Y),(P.width,Y)],fill=(0,255,0) if y%(st*5) else (255,0,0)); d.text((2,Y-5),str(y),fill='black')
P.save(out)
