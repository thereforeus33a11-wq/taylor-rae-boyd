import sys, numpy as np
from PIL import Image, ImageDraw
def grid(path, box, scale=1.0, step=50, out='grid.png', color=(0,255,255)):
    im=Image.open(path).convert('RGB').crop(box)
    im=im.resize((int(im.width*scale),int(im.height*scale)),Image.LANCZOS if scale<1 else Image.NEAREST)
    d=ImageDraw.Draw(im); x0,y0=box[0],box[1]
    for x in range((x0//step+1)*step, box[2], step):
        X=(x-x0)*scale; d.line([(X,0),(X,im.height)],fill=color,width=1); d.text((X+2,2),str(x),fill=color)
    for y in range((y0//step+1)*step, box[3], step):
        Y=(y-y0)*scale; d.line([(0,Y),(im.width,Y)],fill=color,width=1); d.text((2,Y+2),str(y),fill=color)
    im.save(out)
if __name__=='__main__':
    p=sys.argv[1]; box=tuple(int(v) for v in sys.argv[2].split(',')); s=float(sys.argv[3]); st=int(sys.argv[4]); grid(p,box,s,st,sys.argv[5])
