import sys, numpy as np
from PIL import Image, ImageDraw
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/head_sweep/'
# args: out z spec... spec = path:x0:y0:x1:y1
out=sys.argv[1]; z=int(sys.argv[2]); tiles=[]
for spec in sys.argv[3:]:
    p,x0,y0,x1,y1=spec.split(':'); x0,y0,x1,y1=map(int,(x0,y0,x1,y1))
    im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*z,(y1-y0)*z),Image.NEAREST)
    d=ImageDraw.Draw(im)
    for x in range(x0,x1):
        if x%10==0: d.line([((x-x0)*z,0),((x-x0)*z,im.height)],fill=(0,160,255) if x%50 else (255,0,0))
    for y in range(y0,y1):
        if y%10==0: d.line([(0,(y-y0)*z),(im.width,(y-y0)*z)],fill=(0,160,255) if y%50 else (255,0,0))
    d.text((4,4),'%s %d,%d'%(p.split('/')[-1],x0,y0),fill=(255,255,0))
    tiles.append(im)
W=sum(t.width for t in tiles)+8*(len(tiles)-1); H=max(t.height for t in tiles)
S=Image.new('RGB',(W,H),(60,0,60)); x=0
for t in tiles: S.paste(t,(x,0)); x+=t.width+8
S.save(out); print(S.size)
