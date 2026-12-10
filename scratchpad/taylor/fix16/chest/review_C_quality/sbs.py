import sys
from PIL import Image, ImageDraw
# usage: sbs.py kind x0 y0 x1 y1 scale out [grid]
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
k=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=int(sys.argv[6]); out=sys.argv[7]
grid=int(sys.argv[8]) if len(sys.argv)>8 else 0
a=Image.open(S+f'/fix14/front/{k}_v14.png').convert('RGB').crop((x0,y0,x1,y1))
b=Image.open(S+f'/fix16/chest/C/{k}_v16chest.png').convert('RGB').crop((x0,y0,x1,y1))
w,h=a.size
a=a.resize((w*sc,h*sc),Image.NEAREST); b=b.resize((w*sc,h*sc),Image.NEAREST)
im=Image.new('RGB',(w*sc*2+10,h*sc+20),(255,0,255))
im.paste(a,(0,20)); im.paste(b,(w*sc+10,20))
d=ImageDraw.Draw(im)
d.text((4,4),f'v14 {k} {x0},{y0}-{x1},{y1} x{sc}',fill=(0,0,0)); d.text((w*sc+14,4),'C',fill=(0,0,0))
if grid:
  for off in (0,w*sc+10):
    for gx in range((x0//grid+1)*grid,x1,grid):
      X=off+(gx-x0)*sc; d.line([(X,20),(X,24)],fill=(0,0,255)); d.text((X+1,22),str(gx),fill=(0,0,255))
    for gy in range((y0//grid+1)*grid,y1,grid):
      Y=20+(gy-y0)*sc; d.line([(off,Y),(off+4,Y)],fill=(0,0,255)); d.text((off+5,Y-5),str(gy),fill=(0,0,255))
im.save(out)
