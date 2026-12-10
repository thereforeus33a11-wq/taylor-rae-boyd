import numpy as np, sys
from PIL import Image, ImageDraw
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
O=B+'detail/v3/check_skin/'
I=[Image.open(B+'tall5/T5.png').convert('RGB'),Image.open(B+'detail/cand_A.png').convert('RGB'),Image.open(B+'detail/v3/cand_A3.png').convert('RGB')]
def tri(name,box,s,which=(0,1,2),grid=False):
    x0,y0,x1,y1=box; w=(x1-x0)*s; h=(y1-y0)*s
    out=Image.new('RGB',(w*len(which)+8*(len(which)-1),h),(60,60,60))
    for k,i in enumerate(which):
        c=I[i].crop(box).resize((w,h),Image.NEAREST if s>=2 else Image.LANCZOS)
        if grid:
            d=ImageDraw.Draw(c)
            for gx in range(0,x1-x0,10): d.line([(gx*s,0),(gx*s,4)],fill=(0,255,0))
            for gy in range(0,y1-y0,10): d.line([(0,gy*s),(4,gy*s)],fill=(0,255,0))
        out.paste(c,(k*(w+8),0))
    out.save(O+name+'.png')
args=sys.argv[1:]
name=args[0]; box=tuple(map(int,args[1:5])); s=int(args[5]); which=tuple(map(int,args[6])) if len(args)>6 else (0,1,2)
tri(name,box,s,which,grid=True)
