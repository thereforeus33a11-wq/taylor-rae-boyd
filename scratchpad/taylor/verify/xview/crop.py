import sys
from PIL import Image, ImageDraw
n=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); s=float(sys.argv[6]); out=sys.argv[7]
im=Image.open('/home/user/kyoko-agent/taylor/v3/%s.png'%n).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
d=ImageDraw.Draw(im)
step=int(sys.argv[8]) if len(sys.argv)>8 else 50
for yy in range(((y0//step)+1)*step,y1,step):
    Y=int((yy-y0)*s); d.line([(0,Y),(10,Y)],fill=(255,0,0)); d.text((12,Y-5),str(yy),fill=(255,0,0))
for xx in range(((x0//step)+1)*step,x1,step):
    X=int((xx-x0)*s); d.line([(X,0),(X,10)],fill=(0,0,255)); d.text((X-8,12),str(xx),fill=(0,0,255))
im.save(out)
