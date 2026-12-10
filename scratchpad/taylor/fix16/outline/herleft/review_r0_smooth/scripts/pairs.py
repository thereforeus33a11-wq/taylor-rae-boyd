# usage: pairs.py kind out.png scale "label:x0,y0,x1,y1" ...   -> v14 | v16 | changemask-overlay per row
import sys
import numpy as np
from PIL import Image, ImageDraw
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
HL=SCR+'/fix16/outline/herleft'
kind=sys.argv[1]; out=sys.argv[2]; S=int(sys.argv[3]); specs=sys.argv[4:]
v14=Image.open(f'{SCR}/fix14/herleft/{kind}_v14.png').convert('RGB')
v16=Image.open(f'{HL}/{kind}_v16outline.png').convert('RGB')
chg=np.asarray(Image.open(f'{HL}/{kind}_outline_change_mask.png'))>0
rows=[]
for sp in specs:
    lab,b=sp.split(':'); x0,y0,x1,y1=map(int,b.split(','))
    w,h=(x1-x0)*S,(y1-y0)*S
    A=v14.crop((x0,y0,x1,y1)).resize((w,h),Image.NEAREST)
    B=v16.crop((x0,y0,x1,y1)).resize((w,h),Image.NEAREST)
    c=np.asarray(v16.crop((x0,y0,x1,y1))).astype(float)
    m=chg[y0:y1,x0:x1]
    c[m]=c[m]*0.5+np.array([255,0,255])*0.5
    C=Image.fromarray(c.astype(np.uint8)).resize((w,h),Image.NEAREST)
    row=Image.new('RGB',(3*w+20,h+16),'white'); d=ImageDraw.Draw(row)
    row.paste(A,(0,16)); row.paste(B,(w+10,16)); row.paste(C,(2*w+20,16))
    d.text((2,2),f'{lab} v14 {x0},{y0},{x1},{y1}',fill=(0,0,0)); d.text((w+12,2),'v16',fill=(0,0,0)); d.text((2*w+22,2),'v16+change(magenta)',fill=(0,0,0))
    for t in range(0,x1-x0,5):
        for X in (0,w+10,2*w+20):
            d.line([(X+t*S,16),(X+t*S,16+(6 if t%10==0 else 3))],fill=(255,0,0))
    for t in range(0,y1-y0,5):
        d.line([(0,16+t*S),((6 if t%10==0 else 3),16+t*S)],fill=(255,0,0))
    rows.append(row)
W=max(r.size[0] for r in rows); H=sum(r.size[1]+6 for r in rows)
sh=Image.new('RGB',(W,H),'white'); y=0
for r in rows: sh.paste(r,(0,y)); y+=r.size[1]+6
sh.save(out); print(out, sh.size)
