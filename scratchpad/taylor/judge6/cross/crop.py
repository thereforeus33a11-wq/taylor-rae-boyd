import sys
from PIL import Image, ImageDraw
exec(open('meas.py').read().split('for k,f')[0])
# usage: crop.py key x0 y0 x1 y1 scale out [grid]
k,x0,y0,x1,y1,s,out=sys.argv[1:8]
x0,y0,x1,y1=map(int,(x0,y0,x1,y1)); s=float(s)
im=Image.open(files[k]).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
if len(sys.argv)>8:
    step=int(sys.argv[8]); d=ImageDraw.Draw(im)
    for x in range((x0//step+1)*step,x1,step):
        d.line([((x-x0)*s,0),((x-x0)*s,8)],fill=(0,0,255),width=2); d.text(((x-x0)*s+2,10),str(x),fill=(0,0,255))
    for y in range((y0//step+1)*step,y1,step):
        d.line([(0,(y-y0)*s),(8,(y-y0)*s)],fill=(0,0,255),width=2); d.text((10,(y-y0)*s+2),str(y),fill=(0,0,255))
im.save(out)
print(im.size)
