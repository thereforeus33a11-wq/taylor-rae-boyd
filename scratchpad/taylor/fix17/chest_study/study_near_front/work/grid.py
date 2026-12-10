import sys
from PIL import Image, ImageDraw
def grid(src, box, scale, out, step=10, lab=50):
    im=Image.open(src).convert('RGB')
    x0,y0,x1,y1=box
    c=im.crop(box).resize(((x1-x0)*scale,(y1-y0)*scale),Image.LANCZOS)
    d=ImageDraw.Draw(c,'RGBA')
    for x in range((x0//step+1)*step, x1, step):
        X=(x-x0)*scale
        d.line([(X,0),(X,c.size[1])],fill=(0,0,255,60 if x%lab else 140),width=1)
        if x%lab==0: d.text((X+2,2),str(x),fill=(0,0,200,255))
    for y in range((y0//step+1)*step, y1, step):
        Y=(y-y0)*scale
        d.line([(0,Y),(c.size[0],Y)],fill=(0,0,255,60 if y%lab else 140),width=1)
        if y%lab==0: d.text((2,Y+2),str(y),fill=(0,0,200,255))
    c.save(out)
if __name__=='__main__':
    src=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))); s=int(sys.argv[3]); out=sys.argv[4]
    step=int(sys.argv[5]) if len(sys.argv)>5 else 10
    grid(src,box,s,out,step)
