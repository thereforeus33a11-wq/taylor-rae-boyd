"""stack.py KIND x0 y0 x1 y1 SCALE OUT : v14 / v16 / alpha stacked vertically."""
import sys
import numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=T+'/fix16/defs/front/review_r1_quality'
k=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); S=int(sys.argv[6]); out=sys.argv[7]
b=Image.open(f'{T}/fix14/front/{k}_v14.png').convert('RGB').crop((x0,y0,x1,y1))
c=Image.open(f'{T}/fix16/defs/front/{k}_v16defs.png').convert('RGB').crop((x0,y0,x1,y1))
L=np.array(Image.open(f'{T}/fix16/defs/front/{k}_defs_layer.png'))[y0:y1,x0:x1,3]
a=Image.fromarray(255-L).convert('RGB')
w,h=(x1-x0)*S,(y1-y0)*S
sh=Image.new('RGB',(w,3*(h+14)),'white'); d=ImageDraw.Draw(sh)
for i,(n,t) in enumerate([('v14',b),('v16',c),('alpha',a)]):
    sh.paste(t.resize((w,h),Image.NEAREST),(0,i*(h+14)+14)); d.text((2,i*(h+14)),f'{k} {n} x{x0}-{x1} y{y0}-{y1} {S}x',fill=(200,0,0))
sh.save(f'{R}/{out}.png'); print(f'{R}/{out}.png',sh.size)
