from PIL import Image, ImageDraw, ImageFont
import sys
a=Image.open('Q13.png').convert('RGB'); b=Image.open('out_face.png').convert('RGB')
regs=[('1-3 freckles / nose / mouth',(725,260,915,375),3),
      ('4 crown',(690,60,955,175),2),
      ('4 face lock',(730,215,830,370),2),
      ('5 hair: right gap (behind waist)',(925,780,1140,1075),1.5),
      ('5 hair: right outer lock',(1140,800,1215,960),2),
      ('5 hair: left outer lock',(480,805,560,935),2),
      ('5 hair: left gap (arm/torso)',(555,835,675,1000),2),
      ('overview head 1x',(640,40,980,420),1),
      ('overview waist 1x',(420,700,1260,1090),1)]
try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
except Exception: font=ImageFont.load_default()
tiles=[]
for name,(x0,y0,x1,y1),s in regs:
    ca=a.crop((x0,y0,x1,y1)); cb=b.crop((x0,y0,x1,y1))
    W,H=int((x1-x0)*s),int((y1-y0)*s)
    rs=Image.NEAREST if s>=2 else Image.LANCZOS
    ca=ca.resize((W,H),rs); cb=cb.resize((W,H),rs)
    lab=f'{name}  x{x0}-{x1} y{y0}-{y1}  {s}x   BEFORE | AFTER'
    tw=int(font.getlength(lab))+10 if hasattr(font,'getlength') else 400
    t=Image.new('RGB',(max(W*2+30,tw),H+34),'white')
    d=ImageDraw.Draw(t)
    d.text((4,4),lab,fill='black',font=font)
    t.paste(ca,(0,30)); t.paste(cb,(W+30,30))
    tiles.append(t)
# two columns packing
colw=max(t.size[0] for t in tiles)
left=[];right=[];hl=hr=0
for t in sorted(tiles,key=lambda t:-t.size[1]):
    if hl<=hr: left.append(t); hl+=t.size[1]+12
    else: right.append(t); hr+=t.size[1]+12
wl=max(t.size[0] for t in left); wr=max(t.size[0] for t in right) if right else 0
sheet=Image.new('RGB',(wl+wr+40,max(hl,hr)+20),(235,235,235))
y=10
for t in left: sheet.paste(t,(10,y)); y+=t.size[1]+12
y=10
for t in right: sheet.paste(t,(wl+30,y)); y+=t.size[1]+12
sheet.save('face/contact_face.png'); print(sheet.size)
