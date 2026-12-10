import numpy as np
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=S+'/fix16/outline/herright'
R=H+'/review_r0_anatomy'
SRC={'b14':S+'/fix14/herright/bare_v14.png','b16':H+'/bare_v16outline.png',
     'c14':S+'/fix14/herright/clothed_v14.png','c16':H+'/clothed_v16outline.png'}
IM={k:Image.open(v).convert('RGB') for k,v in SRC.items()}
# (id, label, kind, crop box, defect box, scale)
D=[
 ('A1','forearm-buttock T-junction became a fillet (bare)','b',(690,940,770,1070),(705,970,745,1050),3),
 ('A1c','same at forearm-shorts corner (clothed)','c',(690,940,770,1070),(705,970,745,1050),3),
 ('A2','gluteal fold corner rounded, crease floats','b',(660,1250,760,1340),(680,1280,740,1320),3),
 ('A3','nipple nub flattened to a bevel','b',(960,545,1015,610),(985,565,1002,595),5),
 ('A4','tuft wisps past mons contour lost','b',(950,1010,1010,1180),(975,1030,1000,1160),3),
 ('A5','near toe pads smudged, black dots on nail','b',(900,2330,1012,2385),(905,2338,1000,2380),4),
 ('A6','far toe underside blobs + broken nail top','b',(925,2282,1015,2322),(933,2289,1008,2318),4),
 ('A6c','far toe underside specks + nail dash (clothed)','c',(925,2282,1015,2322),(933,2289,1008,2318),4),
 ('A7','arm-back band cut/missing/blotch','b',(695,770,740,900),(708,790,724,885),4),
 ('A8','forearm front line seam + grey smear','b',(780,1030,815,1130),(790,1036,805,1130),4),
 ('A9','band inner edge aliased (Achilles)','b',(698,2270,740,2340),(705,2280,722,2330),5),
 ('A10','back-knee crease cut by band','b',(695,1665,750,1715),(705,1680,740,1702),5),
 ('A11','shoulder band seam + specks','b',(695,480,730,560),(703,498,716,550),5),
 ('A12','glove-pinky junction square cut (clothed)','c',(800,1170,850,1215),(820,1183,833,1202),6),
 ('A13','deltoid break bridged into one line','b',(780,450,880,600),(812,478,845,560),2),
]
tiles=[]
for did,lab,kind,box,dbox,sc in D:
    x0,y0,x1,y1=box
    pair=[]
    for v in ('14','16'):
        im=IM[kind+v].crop(box).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
        dr=ImageDraw.Draw(im)
        if v=='16':
            dx0,dy0,dx1,dy1=dbox
            dr.rectangle([(dx0-x0)*sc,(dy0-y0)*sc,(dx1-x0)*sc,(dy1-y0)*sc],outline=(255,0,255),width=2)
        pair.append(im)
    w=pair[0].size[0]*2+6; h=pair[0].size[1]+22
    t=Image.new('RGB',(w,h),(255,255,255))
    t.paste(pair[0],(0,22)); t.paste(pair[1],(pair[0].size[0]+6,22))
    ImageDraw.Draw(t).text((3,4),f'{did} {kind}{"lothed" if kind=="c" else "are"} v14 | v16  box {dbox}: {lab}',fill=(0,0,0))
    tiles.append(t)
# pack into rows of max width 1500
rows=[];cur=[];cw=0
for t in tiles:
    if cw+t.size[0]>1500 and cur: rows.append(cur);cur=[];cw=0
    cur.append(t);cw+=t.size[0]+8
if cur: rows.append(cur)
W=max(sum(t.size[0]+8 for t in r) for r in rows); Ht=sum(max(t.size[1] for t in r)+8 for r in rows)
out=Image.new('RGB',(W,Ht),(235,235,235)); y=0
for r in rows:
    x=0
    for t in r: out.paste(t,(x,y)); x+=t.size[0]+8
    y+=max(t.size[1] for t in r)+8
out.save(R+'/review_sheet_herright_anatomy.png'); print(out.size)
