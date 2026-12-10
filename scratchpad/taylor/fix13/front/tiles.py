import sys
from PIL import Image, ImageDraw
# tiles.py out_prefix x0 y0 x1 y1 scale step img1 [img2]
pre=sys.argv[1]; x0,y0,x1,y1,sc,st=map(int,sys.argv[2:8]); imgs=sys.argv[8:]
ims=[Image.open(p).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.LANCZOS) for p in imgs]
W=ims[0].width; H=ims[0].height
P=Image.new('RGB',(W*len(ims)+30*len(ims),H+16),'white'); d=ImageDraw.Draw(P)
for i,im in enumerate(ims):
    ox=i*(W+30)+30; P.paste(im,(ox,16))
    for x in range((x0//st+1)*st,x1,st):
        X=ox+(x-x0)*sc; d.line([(X,16),(X,22)],fill='red'); d.text((X+1,2),str(x),fill='black')
        d.line([(X,16+H-6),(X,16+H)],fill='red')
    for y in range((y0//st+1)*st,y1,st):
        Y=16+(y-y0)*sc; d.line([(ox-6,Y),(ox,Y)],fill='red'); d.text((ox-30,Y-5),str(y),fill='black')
P.save(pre)
