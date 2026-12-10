# usage: sheet.py crop x0,y0,x1,y1(crop 1x coords) zoom out.png   -> columns: original(nearest) | cugan | w2xswin, all shown at zoom relative to 1x
import sys, numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/trial_A'
C='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/crops'
n=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2].split(',')); z=int(sys.argv[3]); mode=sys.argv[5] if len(sys.argv)>5 else '2x'
w,h=(x1-x0)*z,(y1-y0)*z
o=Image.open(f'{C}/{n}.png').convert('RGB').crop((x0,y0,x1,y1)).resize((w,h),Image.NEAREST)
cols=[('original',o)]
for m in ['cugan','w2xswin']:
    if mode=='2x':
        im=Image.open(f'{T}/{m}/{n}_2x.png').convert('RGB').crop((2*x0,2*y0,2*x1,2*y1)).resize((w,h),Image.NEAREST)
    else:
        im=Image.open(f'{T}/{m}/{n}_1x.png').convert('RGB').crop((x0,y0,x1,y1)).resize((w,h),Image.NEAREST)
    cols.append((m+('' if mode=='2x' else ' 1x'),im))
G=6; out=Image.new('RGB',(len(cols)*w+(len(cols)-1)*G,h+16),(60,60,60))
d=ImageDraw.Draw(out)
for i,(t,im) in enumerate(cols):
    out.paste(im,(i*(w+G),16)); d.text((i*(w+G)+3,2),t,fill=(255,255,0))
out.save(sys.argv[4])
