import numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'; R=H+'/review_r1_quality'
c=Image.open(f'{H}/bare_v16defs.png').convert('RGB'); b=Image.open(f'{T}/fix14/herleft/bare_v14.png').convert('RGB')
panels=[('D1 rib arc broken: gap (706,764)-(715,779)',(660,680,775,850),4,[(703,760,718,782)]),
        ('D2 knee crease hook + parallel tick',(885,1640,940,1705),6,[(900,1678,912,1695),(917,1680,932,1700)]),
        ('D3 rib start 2-3 px off rim band',(662,680,700,720),8,[(674,686,682,700)]),
        ('N1 fold shadow on rim AA px below notch',(954,1292,972,1312),12,[(962,1298,966,1304)])]
ims=[]
for t,box,z,marks in panels:
    for src,lab in [(b,'v14'),(c,'v16defs')]:
        im=src.crop(box).resize(((box[2]-box[0])*z,(box[3]-box[1])*z),Image.NEAREST)
        d=ImageDraw.Draw(im)
        if lab=='v16defs':
            for m in marks:
                d.rectangle([(m[0]-box[0])*z,(m[1]-box[1])*z,(m[2]-box[0])*z,(m[3]-box[1])*z],outline=(0,200,255),width=2)
        ims.append((f'{t} [{lab}] {z}x',im))
W=sum(im.size[0] for _,im in ims[:2])+10
rows=[ims[i:i+2] for i in range(0,len(ims),2)]
Ht=sum(max(im.size[1] for _,im in r)+18 for r in rows)
Wt=max(sum(im.size[0]+10 for _,im in r) for r in rows)
out=Image.new('RGB',(Wt,Ht),'white'); d=ImageDraw.Draw(out); y=0
for r in rows:
    x=0
    for t,im in r:
        d.text((x+2,y+2),t,fill='black'); out.paste(im,(x,y+16)); x+=im.size[0]+10
    y+=max(im.size[1] for _,im in r)+18
out.save(R+'/q30_defects_summary.png'); print(out.size)
