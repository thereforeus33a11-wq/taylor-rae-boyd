import numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'; R=H+'/review_r0_quality'
b=np.array(Image.open(f'{T}/fix14/herright/bare_v14.png').convert('RGB'))
c=np.array(Image.open(f'{H}/bare_v16defs.png').convert('RGB'))
items=[
 ('Q1 greyer: v14 serratus (ref)', (860,685,912,740),4,b),
 ('Q1 greyer: new ribcage_edge_upper', (950,685,992,770),4,c),
 ('Q2 faint: rib_margin_HL', (895,775,940,848),4,c),
 ('Q3 broken: rib gap 957,764-934,782', (925,745,968,795),4,c),
 ('Q3/Q6 IT dash gap + beading', (795,1395,818,1470),5,c),
 ('Q4 hook: IT end / vastus start', (790,1540,840,1612),4,c),
 ('Q5 blunt clip in rim band: gastro', (690,1975,722,2002),8,c),
 ('Q6 beading: calf groove', (760,1860,784,1930),5,c),
 ('Q7 V-fork: knee crease foot', (744,1672,768,1700),8,c),
 ('Q8 smudge: achilles hollow', (712,2185,768,2300),3,c),
]
ps=[]
for lab,(x0,y0,x1,y1),s,img in items:
    p=Image.fromarray(img[y0:y1,x0:x1]).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
    ps.append((lab+f' {(x0,y0,x1,y1)} x{s}',p))
rows=[ps[:5],ps[5:]]
W=max(sum(p.width+12 for _,p in r) for r in rows); Hs=[max(p.height for _,p in r)+20 for r in rows]
out=Image.new('RGB',(W,sum(Hs)),'white'); d=ImageDraw.Draw(out); y=0
for r,h in zip(rows,Hs):
    x=0
    for lab,p in r:
        out.paste(p,(x,y+18)); d.text((x+2,y+3),lab,fill='black'); x+=p.width+12
    y+=h
out.save(f'{R}/defects_sheet_bare.png'); print(out.size)
