#!/usr/bin/env python3
"""sheets.py: review-round-2 quality sheets: 3x head with numbered defect boxes (clothed, bare), an inset page at 8-12x
(v17 next to v14 or a mirror reference), and a 3x side-by-side with v14."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
SRC={'v14c':T+'fix14/front/clothed_v14.png','v14b':T+'fix14/front/bare_v14.png',
     'v17c':T+'fix16/face17/final/clothed_v17face.png','v17b':T+'fix16/face17/final/bare_v17face.png',
     'r1c':T+'fix16/face17/final/prev_r1/clothed_v17face.png','r1b':T+'fix16/face17/final/prev_r1/bare_v17face.png'}
IM={k:Image.open(v).convert('RGB') for k,v in SRC.items()}
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
D=[ # id, kinds, box (x0,y0,x1,y1), short label
 ('D1','cb',(704,276,734,290),'L eye corner: bar + cross junction (new in r2)'),
 ('D2','cb',(876,248,887,260),'R eye lid end: doubled stub'),
 ('D3','cb',(681,358,692,390),'side-hair edge: blunt end + jog'),
 ('D4','cb',(750,432,766,456),'neck contour L: jog + weight break'),
 ('D4','cb',(835,432,851,456),'neck contour R: jog + weight break'),
 ('D5','cb',(782,290,792,312),'prong face-side edge thin/brown'),
 ('D6','b',(704,156,744,164),'bare: 1-px seam at y 160'),
 ('D7','cb',(640,145,692,275),'L rim dull grey-blue'),
 ('D7','cb',(615,338,642,420),'L rim dull grey-blue'),
 ('D8','cb',(868,98,948,188),'crown strands parallel to outline'),
]
X0,Y0,X1,Y1=600,0,1030,480; S=3
for kind,key in (('c','v17c'),('b','v17b')):
    im=IM[key].crop((X0,Y0,X1,Y1)).resize(((X1-X0)*S,(Y1-Y0)*S),Image.LANCZOS)
    d=ImageDraw.Draw(im)
    for i,(id_,kinds,(a,b,c,e),lab) in enumerate(D):
        if kind not in kinds: continue
        bx=[(a-X0)*S-3,(b-Y0)*S-3,(c-X0)*S+3,(e-Y0)*S+3]
        d.rectangle(bx,outline=(255,0,255),width=3)
        tx=bx[2]+4 if bx[2]+120<im.width else bx[0]-70
        d.rectangle([tx-2,bx[1]-2,tx+44,bx[1]+22],fill=(255,255,255))
        d.text((tx,bx[1]),id_,fill=(200,0,200),font=F(20))
    hdr=Image.new('RGB',(im.width,34),'white'); ImageDraw.Draw(hdr).text((6,6),f'v17face {"clothed" if kind=="c" else "bare"} 3x  (x {X0}-{X1}, y {Y0}-{Y1})  review r2 quality defects',fill='black',font=F(20))
    sh=Image.new('RGB',(im.width,im.height+34),'white'); sh.paste(hdr,(0,0)); sh.paste(im,(0,34))
    sh.save(f'defects_{"clothed" if kind=="c" else "bare"}_3x.png')
# inset page: each defect at high zoom, v17 next to a reference
def tile(key,box,s,flip=False,lab=''):
    t=IM[key].crop(box)
    if flip: t=t.transpose(Image.FLIP_LEFT_RIGHT)
    t=t.resize((t.width*s,t.height*s),Image.NEAREST)
    c=Image.new('RGB',(t.width,t.height+20),'white'); c.paste(t,(0,20)); ImageDraw.Draw(c).text((2,2),lab,fill='black',font=F(13)); return c
rows=[
 ('D1  image-left eye outer corner (10x): v17 | round 1 | v17 right corner mirrored',
  [tile('v17c',(698,266,742,296),10,lab='v17c 698-742,266-296'),tile('r1c',(698,266,742,296),10,lab='round 1'),tile('v17c',(857,266,901,296),10,True,lab='v17c R corner 857-901 mirrored')]),
 ('D2  image-right eye outer lid end (12x): v17 | v17 left lid end mirrored',
  [tile('v17c',(866,240,900,264),12,lab='v17c 866-900,240-264'),tile('v17c',(699,240,733,264),12,True,lab='v17c L lid end 699-733 mirrored')]),
 ('D3  side-hair edge stroke end (10x): v17 | round 1     D5  prong edge (10x)',
  [tile('v17c',(670,350,706,392),10,lab='v17c 670-706,350-392'),tile('r1c',(670,350,706,392),10,lab='round 1'),tile('v17c',(774,286,806,316),10,lab='D5 v17c 774-806,286-316')]),
 ('D4  neck contours at the hair-bottom line (10x): left | right',
  [tile('v17c',(742,426,772,462),10,lab='v17c L 742-772,426-462'),tile('v17c',(830,426,860,462),10,lab='v17c R 830-860,426-462')]),
 ('D6  bare cap seam y 160 (12x)     D7  left rim vs right rim (8x)',
  [tile('v17b',(702,150,746,170),12,lab='v17b 702-746,150-170'),tile('v17c',(636,215,664,262),8,lab='v17c L rim 636-664'),tile('v17c',(930,175,958,222),8,True,lab='v17c R rim 930-958 mirrored')]),
 ('D8  crown strands beside the outline (6x): clothed right crown | v14 same area | bare crown start (10x)',
  [tile('v17c',(868,98,948,188),6,lab='v17c 868-948,98-188'),tile('v14c',(880,80,970,190),5,lab='v14c 880-970,80-190'),tile('v17b',(840,94,880,116),10,lab='v17b 840-880,94-116')]),
]
W=max(sum(t.width for t in ts)+12*len(ts) for _,ts in rows)+10
H=sum(max(t.height for t in ts)+34 for _,ts in rows)+10
pg=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(pg); y=4
for title,ts in rows:
    d.text((6,y),title,fill=(160,0,160),font=F(17)); y+=26; x=6
    for t in ts: pg.paste(t,(x,y)); x+=t.width+12
    y+=max(t.height for t in ts)+8
pg.save('insets_r2.png')
# 3x side by side v14 | v17 for the face (quality look)
box=(680,200,920,420)
ts=[tile(k,box,3,lab=k+' 3x') for k in ('v14c','v17c')]
sb=Image.new('RGB',(sum(t.width for t in ts)+12,ts[0].height),'white'); x=0
for t in ts: sb.paste(t,(x,0)); x+=t.width+12
sb.save('face_3x_v14_v17c.png')
print('ok', pg.size, sb.size)
