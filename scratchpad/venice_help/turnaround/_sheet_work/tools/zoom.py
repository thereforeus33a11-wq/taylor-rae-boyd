"""zoom.py OUT y0 y1 lines(comma) view:x0:x1 [view:x0:x1 ...]  -> side-by-side 1:1 crops with a 10px ruler"""
import sys
from PIL import Image, ImageDraw
VH='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help'
F=VH+'/turnaround/final/clothed_'
out=sys.argv[1]; y0,y1=int(sys.argv[2]),int(sys.argv[3])
lines=[int(v) for v in sys.argv[4].split(',') if v]
tiles=[]
for spec in sys.argv[5:]:
    v,x0,x1=spec.split(':'); x0,x1=int(x0),int(x1)
    c=Image.open(F+v+'.png').convert('RGB').crop((x0,y0,x1,y1))
    d=ImageDraw.Draw(c)
    for y in lines: d.line((0,y-y0,c.width,y-y0),fill=(255,0,0),width=1)
    for y in range(y0-y0%10,y1,10):
        L=16 if y%50==0 else 7
        d.line((0,y-y0,L,y-y0),fill=(0,0,255),width=1)
        if y%50==0: d.text((18,y-y0-5),str(y),fill=(0,0,160))
    d.text((4,4),v,fill=(0,0,0))
    tiles.append(c)
W=sum(t.width for t in tiles)+8*(len(tiles)-1)
S=Image.new('RGB',(W,y1-y0),'white');x=0
for t in tiles: S.paste(t,(x,0)); x+=t.width+8
S.save(out)
