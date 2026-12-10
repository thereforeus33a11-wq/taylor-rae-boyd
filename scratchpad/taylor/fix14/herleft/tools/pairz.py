# python pairz.py out x0 y0 x1 y1 scale img1 img2 ...  -> side-by-side crops, nearest, with grid labels every 50px
import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; x0,y0,x1,y1,sc=map(int,sys.argv[2:7]); ps=sys.argv[7:]
w=(x1-x0)*sc; h=(y1-y0)*sc
C=Image.new('RGB',(len(ps)*(w+8)+30,h+20),'white'); d=ImageDraw.Draw(C)
for i,p in enumerate(ps):
    im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1)).resize((w,h),Image.NEAREST if sc>=3 else Image.LANCZOS)
    X=30+i*(w+8); C.paste(im,(X,20))
    for x in range((x0//50+1)*50,x1,50):
        d.line([(X+(x-x0)*sc,14),(X+(x-x0)*sc,20)],fill='red'); d.text((X+(x-x0)*sc+2,2),str(x),fill='black')
for y in range((y0//50+1)*50,y1,50):
    d.line([(24,20+(y-y0)*sc),(30,20+(y-y0)*sc)],fill='red'); d.text((0,20+(y-y0)*sc-5),str(y),fill='black')
C.save(out)
