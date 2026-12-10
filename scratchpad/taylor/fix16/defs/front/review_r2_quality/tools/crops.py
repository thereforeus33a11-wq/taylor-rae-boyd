"""crops.py KIND x0 y0 x1 y1 SCALE OUTNAME [tiles]  tiles: comma list of v14,v16,diff,alpha,layer (default v14,v16,diff)"""
import sys
import numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=T+'/fix16/defs/front/review_r2_quality'
k=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); S=float(sys.argv[6]); out=sys.argv[7]
tl=(sys.argv[8] if len(sys.argv)>8 else 'v14,v16,diff').split(',')
vert=len(sys.argv)>9 and sys.argv[9]=='v'
b=Image.open(f'{T}/fix14/front/{k}_v14.png').convert('RGB')
c=Image.open(f'{T}/fix16/defs/front/{k}_v16defs.png').convert('RGB')
L=np.array(Image.open(f'{T}/fix16/defs/front/{k}_defs_layer.png'))
box=(x0,y0,x1,y1)
bb=np.array(b.crop(box)).astype(int); cc=np.array(c.crop(box)).astype(int)
tiles=[]
for t in tl:
    if t=='v14': tiles.append(('v14',b.crop(box)))
    if t=='v16': tiles.append(('v16',c.crop(box)))
    if t=='diff':
        d=np.clip(255-np.abs(bb-cc).max(2)*3,0,255).astype(np.uint8); tiles.append(('diff x3',Image.fromarray(d).convert('RGB')))
    if t=='alpha':
        tiles.append(('alpha',Image.fromarray(255-L[y0:y1,x0:x1,3]).convert('RGB')))
    if t=='layer':
        lay=Image.fromarray(L[y0:y1,x0:x1]); bg=Image.new('RGBA',lay.size,(255,255,255,255)); tiles.append(('layer/white',Image.alpha_composite(bg,lay).convert('RGB')))
w,h=int((x1-x0)*S),int((y1-y0)*S)
if vert:
    sheet=Image.new('RGB',(w,len(tiles)*(h+14)),'white'); dr=ImageDraw.Draw(sheet)
    for i,(n,t) in enumerate(tiles):
        sheet.paste(t.resize((w,h),Image.NEAREST),(0,i*(h+14)+14)); dr.text((2,i*(h+14)+1),f'{k} {n} {x0},{y0}-{x1},{y1} {S}x',fill=(200,0,0))
else:
    sheet=Image.new('RGB',(len(tiles)*(w+6),h+14),'white')
    dr=ImageDraw.Draw(sheet)
    for i,(n,t) in enumerate(tiles):
        sheet.paste(t.resize((w,h),Image.NEAREST),(i*(w+6),14))
        dr.text((i*(w+6)+2,1),f'{k} {n} {x0},{y0}-{x1},{y1} {S}x',fill=(200,0,0))
sheet.save(f'{R}/{out}.png'); print(out, sheet.size)
