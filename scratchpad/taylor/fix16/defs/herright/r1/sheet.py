"""sheet_herright.png: every changed region, v14 vs v16defs, bare and clothed, at 2x (nearest)."""
import numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'; H=T+'/fix16/defs/herright'
R=[('torso: costal margin, collarbone (bare; clothed shirt covers it)',(840,485,1000,860)),
   ('hip side + buttock form, under-curve, gluteal fold',(635,990,960,1320)),
   ('thigh: IT groove + back-side shade, vastus line, thigh-back groove',(700,1330,880,1620)),
   ('knee: back crease, tendon tick, patellar accent',(715,1605,870,1760)),
   ('calf groove + shade, gastrocnemius edge',(690,1770,820,2000))]
im={k:Image.open(p).convert('RGB') for k,p in [('b0',f'{T}/fix14/herright/bare_v14.png'),('b1',f'{H}/bare_v16defs.png'),
                                               ('c0',f'{T}/fix14/herright/clothed_v14.png'),('c1',f'{H}/clothed_v16defs.png')]}
S=2; pad=8; rows=[]
for title,(x0,y0,x1,y1) in R:
    w,h=(x1-x0)*S,(y1-y0)*S
    row=Image.new('RGB',(4*(w+pad),h+34),(28,28,28)); d=ImageDraw.Draw(row)
    d.text((4,2),f'{title}   box ({x0},{y0})-({x1},{y1}), 2x',fill=(255,255,255))
    for i,(k,lab) in enumerate([('b0','v14 bare'),('b1','v16defs bare'),('c0','v14 clothed'),('c1','v16defs clothed')]):
        row.paste(im[k].crop((x0,y0,x1,y1)).resize((w,h),Image.NEAREST),(i*(w+pad),32))
        d.text((i*(w+pad)+4,18),lab,fill=(255,230,0))
    rows.append(row)
W=max(r.width for r in rows); Ht=sum(r.height for r in rows)+20
sheet=Image.new('RGB',(W,Ht),(28,28,28)); y=0
d=ImageDraw.Draw(sheet)
for r in rows: sheet.paste(r,(0,y)); y+=r.height
d.text((4,y+4),'herright fix round 1: same strokes in bare and clothed (clothed shows them wherever the skin shows); 0 px differ on skin the two v14 bases share',fill=(180,180,180))
sheet.save(f'{H}/sheet_herright.png'); print(sheet.size)
