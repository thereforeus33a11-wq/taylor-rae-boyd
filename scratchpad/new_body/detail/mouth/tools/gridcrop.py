import sys
from PIL import Image, ImageDraw
def gridcrop(src,box,s,out,step=10,resample=Image.NEAREST):
    im=Image.open(src).convert('RGB') if isinstance(src,str) else src
    x0,y0,x1,y1=box
    c=im.crop(box).resize(((x1-x0)*s,(y1-y0)*s),resample)
    d=ImageDraw.Draw(c)
    for x in range((x0//step+1)*step,x1,step):
        d.line([((x-x0)*s,0),((x-x0)*s,5)],fill=(0,255,0)); d.text(((x-x0)*s+2,5),str(x),fill=(0,140,255))
    for y in range((y0//step+1)*step,y1,step):
        d.line([(0,(y-y0)*s),(5,(y-y0)*s)],fill=(0,255,0)); d.text((7,(y-y0)*s-5),str(y),fill=(0,140,255))
    c.save(out)
if __name__=='__main__':
    src,out=sys.argv[1],sys.argv[2]; box=tuple(map(int,sys.argv[3].split(','))); s=int(sys.argv[4])
    gridcrop(src,box,s,out,int(sys.argv[5]) if len(sys.argv)>5 else 10, Image.LANCZOS if (len(sys.argv)>6 and sys.argv[6]=='l') else Image.NEAREST)
