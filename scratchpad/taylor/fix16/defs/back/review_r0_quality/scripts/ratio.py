import sys,numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D=T+'/fix16/defs/back'; R=D+'/review_r0_quality'
k=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2].split(',')); s=int(sys.argv[3]); name=sys.argv[4]
b=np.array(Image.open(f'{T}/fix14/back/{k}_v14.png').convert('RGB')).astype(float)[y0:y1,x0:x1]
c=np.array(Image.open(f'{D}/{k}_v16defs.png').convert('RGB')).astype(float)[y0:y1,x0:x1]
L=lambda a:0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
r=L(c)/np.maximum(L(b),1)
v=np.clip((1-r)/0.35*255,0,255).astype(np.uint8)   # 0 = no change, 255 = 35% darker
im=Image.fromarray(v).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST).convert('RGB')
d=ImageDraw.Draw(im)
for gx in range((x0//25+1)*25,x1,25): d.line([((gx-x0)*s,0),((gx-x0)*s,8 if gx%50 else 16)],fill=(255,0,0))
for gy in range((y0//25+1)*25,y1,25): d.line([(0,(gy-y0)*s),(8 if gy%50 else 16,(gy-y0)*s)],fill=(255,0,0))
d.text((20,4),f'{k} relative luma drop (white=35%) x{x0}-{x1} y{y0}-{y1} {s}x; ticks 25px',fill=(0,255,255))
im.save(f'{R}/{name}.png'); print(name, im.size, 'max rel drop %.3f'%(1-r.min()))
