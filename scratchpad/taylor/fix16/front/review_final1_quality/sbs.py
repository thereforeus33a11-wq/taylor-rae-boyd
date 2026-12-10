import sys
from PIL import Image, ImageDraw
# usage: sbs.py out scale x0 y0 x1 y1 img1 img2 [img3...]
out=sys.argv[1]; sc=float(sys.argv[2]); x0,y0,x1,y1=map(int,sys.argv[3:7]); imgs=sys.argv[7:]
w=int((x1-x0)*sc); h=int((y1-y0)*sc)
canvas=Image.new('RGB',(w*len(imgs)+10*(len(imgs)-1),h+20),(255,255,255))
d=ImageDraw.Draw(canvas)
for i,p in enumerate(imgs):
    im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1)).resize((w,h),Image.NEAREST)
    canvas.paste(im,(i*(w+10),20))
    d.text((i*(w+10)+4,4),p.split('/')[-1]+f' [{x0},{y0}]',fill=(0,0,0))
canvas.save(out)
