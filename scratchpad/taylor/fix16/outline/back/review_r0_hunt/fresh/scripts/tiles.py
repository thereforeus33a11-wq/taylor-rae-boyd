import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
O=S+'/fix16/outline/back/review_r0_hunt/fresh'
def load(p): return Image.open(p).convert('RGB')
def panel(im, box, z, grid=40):
    x0,y0,x1,y1=box
    c=im.crop(box).resize(((x1-x0)*z,(y1-y0)*z),Image.NEAREST)
    M=34
    out=Image.new('RGB',(c.width+M,c.height+M),(255,255,255))
    out.paste(c,(M,M))
    d=ImageDraw.Draw(out)
    for x in range((x0//grid+1)*grid, x1, grid):
        X=M+(x-x0)*z; d.line([(X,M-6),(X,M)],fill=(0,0,0)); d.text((X-12,2),str(x),fill=(0,0,0))
        d.text((X-12,14),'',fill=(0,0,0))
    for y in range((y0//grid+1)*grid, y1, grid):
        Y=M+(y-y0)*z; d.line([(M-6,Y),(M,Y)],fill=(0,0,0)); d.text((0,Y-5),str(y),fill=(0,0,0))
    return out
def pair(kind, box, z, name, base=True):
    a=load(f'{S}/fix14/back/{kind}_v14.png'); b=load(f'{S}/fix16/outline/back/{kind}_v16outline.png')
    pb=panel(b,box,z)
    if base:
        pa=panel(a,box,z)
        c=Image.new('RGB',(pa.width+pb.width+10,pa.height),(255,0,0))
        c.paste(pa,(0,0)); c.paste(pb,(pa.width+10,0))
    else: c=pb
    c.save(f'{O}/{name}.png'); return c.size
if __name__=='__main__':
    kind=sys.argv[1]; z=int(sys.argv[2]); x0,y0,x1,y1=map(int,sys.argv[3:7]); name=sys.argv[7]; base=len(sys.argv)<9 or sys.argv[8]!='nobase'
    print(pair(kind,(x0,y0,x1,y1),z,name,base))
