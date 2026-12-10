import numpy as np
from PIL import Image, ImageDraw
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
HR=SCR+'/fix16/outline/herright'
ims={}
for k in ('bare','clothed'):
    ims[k]=(Image.open(f'{SCR}/fix14/herright/{k}_v14.png').convert('RGB'),Image.open(f'{HR}/{k}_v16outline.png').convert('RGB'))
items=[
 ('D1 elbow band end + pale rim','bare',(696,775,740,890)),
 ('D2 deltoid top band seam','bare',(690,480,740,560)),
 ('D3 chest start seam','bare',(850,470,895,505)),
 ('D4 wrist line step + blob','bare',(780,1025,825,1075)),
 ('D5 noisy strip by hand line','bare',(722,1005,760,1060)),
 ('D6 V-line bead start','bare',(935,1060,975,1100)),
 ('D7 gluteal fold corner/crease','bare',(665,1265,735,1325)),
 ('D8 freckle removed','bare',(660,1225,690,1255)),
 ('D9 band bulge buttock','bare',(635,1190,680,1235)),
 ('D10 doubled band calf','bare',(672,1745,725,1810)),
 ('D12 near toe smudges','bare',(900,2350,965,2385)),
 ('D13 big toenail blobs','bare',(965,2335,1003,2370)),
 ('D14 far toe underside','bare',(925,2296,1005,2322)),
 ('D16 tuft cut at band','bare',(960,1030,1010,1110)),
 ('D17 speckled arm rim','bare',(794,670,824,750)),
 ('D22 cuff/hem ink blob','clothed',(790,1078,830,1105)),
 ('D23 glove corner step','clothed',(808,1178,842,1210)),
 ('D24 doubled band hem fade','clothed',(632,1135,672,1200)),
 ('D25 heel band seam','clothed',(688,2295,730,2360)),
]
S=3; pad=8
rows=[]
for name,k,(x0,y0,x1,y1) in items:
    a,b=ims[k]
    w,h=x1-x0,y1-y0
    sc=max(2,min(6,int(200/max(w,h))))
    A=a.crop((x0,y0,x1,y1)).resize((w*sc,h*sc),Image.NEAREST)
    B=b.crop((x0,y0,x1,y1)).resize((w*sc,h*sc),Image.NEAREST)
    t=Image.new('RGB',(2*w*sc+pad*3,h*sc+18),(255,255,255))
    t.paste(A,(pad,16)); t.paste(B,(2*pad+w*sc,16))
    ImageDraw.Draw(t).text((pad,2),f'{name} [{k}] {x0},{y0}-{x1},{y1} x{sc}  v14|v16',fill=(0,0,0))
    rows.append(t)
# pack into 2 columns
colw=max(r.width for r in rows)
half=(len(rows)+1)//2
cols=[rows[:half],rows[half:]]
H=max(sum(r.height for r in c) for c in cols)
out=Image.new('RGB',(2*colw+10,H),(235,235,235))
for ci,c in enumerate(cols):
    y=0
    for r in c:
        out.paste(r,(ci*(colw+10),y)); y+=r.height
out.save('summary_defects_herright.png')
print(out.size)
