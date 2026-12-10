"""crops.py KIND x0 y0 x1 y1 SCALE OUTNAME [mode]
Writes a sheet: v14 | v16defs | diff (x4 amplified, inverted) | layer alpha, nearest neighbour at SCALE."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=T+'/fix16/defs/front/review_r1_quality'
k=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); S=int(sys.argv[6]); out=sys.argv[7]
mode=sys.argv[8] if len(sys.argv)>8 else 'full'
b=Image.open(f'{T}/fix14/front/{k}_v14.png').convert('RGB')
c=Image.open(f'{T}/fix16/defs/front/{k}_v16defs.png').convert('RGB')
L=np.array(Image.open(f'{T}/fix16/defs/front/{k}_defs_layer.png'))
box=(x0,y0,x1,y1)
bb=np.array(b.crop(box)).astype(int); cc=np.array(c.crop(box)).astype(int)
d=np.clip(255-np.abs(bb-cc).max(2)*4,0,255).astype(np.uint8)
a=255-L[y0:y1,x0:x1,3]
tiles=[('v14',b.crop(box)),('v16',c.crop(box))]
if mode=='full':
    tiles+= [('diff x4',Image.fromarray(d).convert('RGB')),('alpha',Image.fromarray(a).convert('RGB'))]
w,h=(x1-x0)*S,(y1-y0)*S
sheet=Image.new('RGB',(len(tiles)*(w+6),h+16),'white')
dr=ImageDraw.Draw(sheet)
for i,(n,t) in enumerate(tiles):
    sheet.paste(t.resize((w,h),Image.NEAREST),(i*(w+6),16))
    dr.text((i*(w+6)+2,2),f'{k} {n} x{x0}-{x1} y{y0}-{y1} {S}x',fill=(200,0,0))
sheet.save(f'{R}/{out}.png')
print(f'{R}/{out}.png', sheet.size)
