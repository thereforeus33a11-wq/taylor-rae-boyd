# evidence crops: per landmark, render crop | v14 crop at 2x with the measured line
import json, cv2, numpy as np, sys
sys.path.insert(0,'tools')
from figmask import P
from PIL import Image, ImageDraw, ImageFont
D=json.load(open('landmarks.json')); a,f=D['af7'],D['fb']
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
imgs={k:Image.open(P[k]).convert('RGB') for k in ('af7','fb','fc')}
# (landmark, render img, render cx, v14 img, v14 cx, halfwidth, halfheight, scale)
R=[('crown','af7',820,'fb',820,110,30,2),('eye','af7',791,'fb',801,90,30,2),('chin','af7',797,'fb',805,70,25,2.5),
   ('shoulder','af7',990,'fb',975,70,30,2),('nipple','af7',710,'fb',708,60,22,2.5),('hem','af7',785,'fc',800,70,20,2.5),
   ('navel','af7',762,'fb',800,40,30,2.5),('waistband','af7',745,'fc',790,70,25,2),('button','af7',752,'fc',800,50,20,2.5),
   ('crotch','af7',778,'fb',795,55,30,2.5),('knee','af7',672,'fb',684,80,75,1.3),('ankle','af7',640,'fb',655,80,70,1.3),('sole','af7',640,'fb',655,90,40,1.5)]
rows=[]
for lm,ka,xa,kf,xf,hw,hh,s in R:
    tiles=[]
    for k,x,d,col in [(ka,xa,a,(220,0,0)),(kf,xf,f,(0,90,220))]:
        y=d[lm]; im=imgs[k].crop((x-hw,int(y-hh),x+hw,int(y+hh)))
        im=im.resize((int(2*hw*s),int(2*hh*s)),Image.LANCZOS)
        dr=ImageDraw.Draw(im); Y=(y-int(y-hh))*s
        dr.line([(0,Y),(im.width*0.18,Y)],fill=col,width=2); dr.line([(im.width*0.82,Y),(im.width,Y)],fill=col,width=2)
        tiles.append((im,f"{'render af7' if k=='af7' else 'v14 '+('bare' if k=='fb' else 'clothed')}: y {y}, h {d['sole']-y}"))
    w=sum(t[0].width for t in tiles)+20; h=max(t[0].height for t in tiles)+38
    o=Image.new('RGB',(w+130,h),'white'); dr=ImageDraw.Draw(o); dr.text((4,4),lm,fill='black',font=FB)
    x=130
    for im,lab in tiles:
        o.paste(im,(x,20)); dr.text((x,2),lab,fill='black',font=F); x+=im.width+20
    rows.append(o)
W=max(r.width for r in rows); H=sum(r.height for r in rows)
# two columns
half=(len(rows)+1)//2
c1,c2=rows[:half],rows[half:]
H=max(sum(r.height for r in c1),sum(r.height for r in c2))+30
W1=max(r.width for r in c1); W2=max(r.width for r in c2)
o=Image.new('RGB',(W1+W2+20,H),'white'); y=0
for r in c1: o.paste(r,(0,y)); y+=r.height
y=0
for r in c2: o.paste(r,(W1+20,y)); y+=r.height
ImageDraw.Draw(o).text((4,H-22),"Landmark evidence: render af7a4a11 (red ticks) vs v14 front (blue ticks), original pixels enlarged. Knee = patella centre (not the band-aid); ankle = malleolus; sole = toe tips.",fill='black',font=F)
o.save('G1_render_vs_front_landmarks.png'); print(o.size)
