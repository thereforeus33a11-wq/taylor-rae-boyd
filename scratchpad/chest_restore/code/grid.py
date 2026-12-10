import sys
from common import *
from PIL import ImageDraw
def grid(p,box,out,step=20,lab=100,scale=1.0):
    a=Image.open(p).convert('RGB').crop(box)
    if scale!=1: a=a.resize((int(a.width*scale),int(a.height*scale)),Image.LANCZOS)
    d=ImageDraw.Draw(a)
    x0,y0,x1,y1=box
    for x in range((x0//step+1)*step,x1,step):
        X=(x-x0)*scale; c=(0,255,255) if x%lab==0 else (0,90,90)
        if x%lab==0 or step>=20: d.line([(X,0),(X,a.height)],fill=c,width=1)
        if x%lab==0: d.text((X+2,2),str(x),fill=(255,255,0))
    for y in range((y0//step+1)*step,y1,step):
        Y=(y-y0)*scale; c=(0,255,255) if y%lab==0 else (0,90,90)
        d.line([(0,Y),(a.width,Y)],fill=c,width=1)
        if y%lab==0: d.text((2,Y+2),str(y),fill=(255,255,0))
    a.save(out)
if __name__=='__main__':
    p,out=sys.argv[1],sys.argv[2]; box=tuple(int(v) for v in sys.argv[3].split(',')); step=int(sys.argv[4]) if len(sys.argv)>4 else 20
    sc=float(sys.argv[5]) if len(sys.argv)>5 else 1.0
    grid(p,box,out,step,100,sc)
