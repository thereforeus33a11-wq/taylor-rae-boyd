#!/usr/bin/env python3
"""Round-1 quality review sheets: numbered defect boxes at 3x, and 8x insets with comparisons."""
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
OUT=T+'/fix16/face17/final/review_r1_quality'
SRC={'v14c':T+'/fix14/front/clothed_v14.png','v14b':T+'/fix14/front/bare_v14.png',
 'v17c':T+'/fix16/face17/final/clothed_v17face.png','v17b':T+'/fix16/face17/final/bare_v17face.png',
 'r0c':T+'/fix16/face17/final/prev_r0/clothed_v17face.png','r0b':T+'/fix16/face17/final/prev_r0/bare_v17face.png'}
IM={k:Image.open(v).convert('RGB') for k,v in SRC.items()}
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
Fs=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
# id, label, boxes, images-affected, compare-with
D=[
 ('R1','lock tip tangle by nose bridge',[(784,266,812,312)],'cb',['v14c','r0c','v17c']),
 ('R2','aliased dashes, inner crease ends',[(830,250,843,265),(755,250,770,265)],'cb',['r0c','v17c']),
 ('R3','nose foot broken (checkerboard)',[(796,328,804,335)],'cb',['r0c','v17c']),
 ('R4','flat-fill box seam y=338/339',[(646,330,690,350)],'cb',['r0c','v17c']),
 ('R5','skin beads above hair-bottom line',[(845,435,865,442)],'cb',['v14c','v17c']),
 ('R6','hair tip x~930 un-inked, stepped',[(915,436,938,449)],'cb',['v14c','v17c','v17b']),
 ('R7','shoulder line step + seam (Q10 chip)',[(600,435,652,446)],'cb',['v14c','v17c','v17b']),
 ('R8','bare crown junction smudges/hole',[(811,89,825,98),(838,96,850,104)],'b',['r0b','v17b','v17c']),
 ('R9','left outline fork/crossing',[(642,220,657,246)],'cb',['r0c','v17c']),
 ('R10','temple cream sliver + grey speck',[(879,240,890,257)],'cb',['v17c','v17b']),
]
def big(key,tag):
    x0,y0,x1,y1=600,60,1022,490; s=3
    im=IM[key].crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),Image.LANCZOS)
    d=ImageDraw.Draw(im)
    for did,lab,boxes,which,_ in D:
        if tag not in which: continue
        for b in boxes:
            r=[(b[0]-x0)*s-3,(b[1]-y0)*s-3,(b[2]-x0)*s+3,(b[3]-y0)*s+3]
            d.rectangle(r,outline=(255,0,0),width=3)
            d.text((r[0],r[1]-20),did,fill=(255,0,0),font=F)
    can=Image.new('RGB',(im.width,im.height+30),'white'); can.paste(im,(0,30))
    ImageDraw.Draw(can).text((6,6),f'{key} final r1, 3x Lanczos, x{x0}-{x1} y{y0}-{y1}; red = defect boxes (see insets)',fill='black',font=F)
    can.save(f'{OUT}/defects_{"clothed" if tag=="c" else "bare"}_3x.png')
big('v17c','c'); big('v17b','b')
for did,lab,boxes,which,cmp in D:
    xs=[b[0] for b in boxes]+[b[2] for b in boxes]; ys=[b[1] for b in boxes]+[b[3] for b in boxes]
    m=8; X0,Y0,X1,Y1=min(xs)-m,min(ys)-m,max(xs)+m,max(ys)+m
    s=max(4,min(10,int(560/max(X1-X0,Y1-Y0))))
    tiles=[]
    for k in cmp:
        t=IM[k].crop((X0,Y0,X1,Y1)).resize(((X1-X0)*s,(Y1-Y0)*s),Image.NEAREST); d=ImageDraw.Draw(t)
        if k.startswith('v17'):
            for b in boxes: d.rectangle([(b[0]-X0)*s,(b[1]-Y0)*s,(b[2]-X0)*s,(b[3]-Y0)*s],outline=(255,0,0),width=2)
        tiles.append((k,t))
    W=sum(t.width for _,t in tiles)+10*(len(tiles)-1); H=tiles[0][1].height+48
    can=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(can)
    d.text((4,2),f'{did}: {lab}   box(es) {boxes}   {s}x nearest',fill='black',font=Fs)
    x=0
    for k,t in tiles:
        can.paste(t,(x,44)); d.text((x+4,24),k+(' (r1 final)' if k.startswith('v17') else ''),fill=(0,0,160),font=Fs); x+=t.width+10
    can.save(f'{OUT}/inset_{did}.png')
print('ok')
