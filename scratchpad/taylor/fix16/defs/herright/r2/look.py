"""look.py: v14 | r1 | r2 crops at a scale, with coordinate ticks. Usage: look.py kind name scale x0 y0 x1 y1 [extra_img]"""
import sys
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'; H=T+'/fix16/defs/herright'
kind,name=sys.argv[1],sys.argv[2]; s=float(sys.argv[3]); x0,y0,x1,y1=map(int,sys.argv[4:8])
ims=[('v14',f'{T}/fix14/herright/{kind}_v14.png'),('r1',f'{H}/archive_r1/{kind}_v16defs.png'),('r2',f'{H}/r2/out/{kind}_defs_composite.png')]+[(p.split('/')[-1][:20],p) for p in sys.argv[8:]]
w=int((x1-x0)*s); h=int((y1-y0)*s)
S=Image.new('RGB',(len(ims)*(w+8),h+30),(30,30,30)); d=ImageDraw.Draw(S)
for i,(lab,p) in enumerate(ims):
    im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1)).resize((w,h),Image.NEAREST if s>=2 else Image.LANCZOS)
    S.paste(im,(i*(w+8),30)); d.text((i*(w+8)+3,2),f'{lab} {kind} {x0},{y0}',fill=(255,255,0))
    step=10 if (x1-x0)<=120 else 20 if (x1-x0)<=260 else 50
    for x in range((x0//step+1)*step,x1,step): d.line([(i*(w+8)+(x-x0)*s,22),(i*(w+8)+(x-x0)*s,29)],fill=(90,160,255))
S.save(f'{H}/r2/look/{name}.png')
