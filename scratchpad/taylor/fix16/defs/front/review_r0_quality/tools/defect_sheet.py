import numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D=T+'/fix16/defs/front'; R=D+'/review_r0_quality'
ims={}
def g(k,v):
    if (k,v) not in ims:
        ims[k,v]=Image.open(f'{T}/fix14/front/{k}_v14.png' if v=='v14' else f'{D}/{k}_v16defs.png').convert('RGB')
    return ims[k,v]
rows=[
 ('D1 collar L: line crosses hair lock + dark knot at inner/outer join (bare)','bare',(640,446,680,466),8),
 ('D1 collar L clothed: stray dashes on hair lock / at trim','clothed',(648,446,680,466),8),
 ('D2 collar R: dark knot at inner/outer join; old hairline 1 row above (bare)','bare',(918,446,968,466),8),
 ('D2 collar R clothed: dark nub at trim','clothed',(915,446,945,466),8),
 ('D3 rib L: extension darker than v14 stroke, value step y~694','bare',(655,676,695,730),7),
 ('D4 cleft bottom: blunt end y1170 + light neck y1171-1172 before arch','bare',(788,1152,810,1178),10),
 ('D5 ankle L: blunt mask-cut start against rim band','bare',(600,2248,644,2286),7),
 ('D6 ankle R: free stroke ends 3-4 px from outline (near-miss / split)','bare',(978,2240,1006,2290),7),
 ('D7 V L clothed: near-black to waistband, 1-2 px light gap at end','clothed',(686,1000,712,1028),9),
 ('D8 mons: two centre-weighted oval smudges','bare',(768,1118,832,1150),6),
]
tiles=[]
for lab,k,box,S in rows:
    x0,y0,x1,y1=box; w,h=(x1-x0)*S,(y1-y0)*S
    a=g(k,'v14').crop(box).resize((w,h),Image.NEAREST); b=g(k,'new').crop(box).resize((w,h),Image.NEAREST)
    t=Image.new('RGB',(2*w+30,h+34),'white'); d=ImageDraw.Draw(t)
    d.text((4,3),lab,fill=(160,0,0)); d.text((4,18),f'{k} v14 {box} x{S}',fill=(0,0,140)); d.text((w+24,18),'v16defs',fill=(0,0,140))
    t.paste(a,(4,32)); t.paste(b,(w+24,32)); tiles.append(t)
W=max(t.width for t in tiles); H=sum(t.height+8 for t in tiles)
out=Image.new('RGB',(W,H),(225,225,225)); y=0
for t in tiles: out.paste(t,(0,y)); y+=t.height+8
out.save(R+'/defects_sheet.png'); print(R+'/defects_sheet.png',out.size)
