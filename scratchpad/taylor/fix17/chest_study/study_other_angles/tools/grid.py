import sys
from PIL import Image, ImageDraw, ImageFont
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def font(s=14):
    try: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s)
    except: return ImageFont.load_default()
def gridcrop(src, box, scale, out, step=10, label_every=50, color=(0,255,255)):
    im=Image.open(U+src if not src.startswith('/') else src).convert('RGB')
    x0,y0,x1,y1=box
    c=im.crop(box).resize(((x1-x0)*scale,(y1-y0)*scale),Image.NEAREST)
    d=ImageDraw.Draw(c,'RGBA'); f=font(12)
    for x in range((x0//step)*step,x1+1,step):
        if x<x0: continue
        X=(x-x0)*scale
        a=140 if x%label_every==0 else 50
        d.line([(X,0),(X,c.height)],fill=color+(a,),width=1)
        if x%label_every==0: d.text((X+2,2),str(x),fill=(255,255,0),font=f,stroke_width=2,stroke_fill=(0,0,0))
    for y in range((y0//step)*step,y1+1,step):
        if y<y0: continue
        Y=(y-y0)*scale
        a=140 if y%label_every==0 else 50
        d.line([(0,Y),(c.width,Y)],fill=color+(a,),width=1)
        if y%label_every==0: d.text((2,Y+2),str(y),fill=(255,255,0),font=f,stroke_width=2,stroke_fill=(0,0,0))
    c.save(out); print(out,c.size)
if __name__=='__main__':
    src=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))); sc=int(sys.argv[3]); out=sys.argv[4]
    step=int(sys.argv[5]) if len(sys.argv)>5 else 10
    le=int(sys.argv[6]) if len(sys.argv)>6 else 50
    gridcrop(src,box,sc,out,step,le)
