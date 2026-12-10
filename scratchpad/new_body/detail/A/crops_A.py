from PIL import Image, ImageDraw, ImageFont
T=Image.open('../../tall5/T5.png').convert('RGB'); C=Image.open('../cand_A.png').convert('RGB')
PW=760; GAP=16; LBL=44
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26); f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
except Exception: F=f2=ImageFont.load_default()
def pair(boxes):
    outs=[]
    for im in (T,C):
        parts=[im.crop(b) for b in boxes]
        h=max(p.size[1] for p in parts); w=sum(p.size[0] for p in parts)+8*(len(parts)-1)
        c=Image.new('RGB',(w,h),(13,13,13)); x=0
        for p in parts: c.paste(p,(x,0)); x+=p.size[0]+8
        s=PW/w; outs.append(c.resize((PW,int(h*s)),Image.LANCZOS))
    return outs
rows=[('FACE (eyes untouched)',[(840,280,1090,470)]),
      ('NECK / COLLAR + LEFT ARM',[(850,480,1060,620),(430,780,760,1180)]),
      ('ABDOMEN',[(700,1030,1210,1200)]),
      ('HANDS',[(130,1150,480,1460),(1440,1150,1810,1440)])]
blocks=[]
for name,boxes in rows:
    a,b=pair(boxes); h=a.size[1]
    blk=Image.new('RGB',(PW*2+GAP*3,h+LBL+GAP),(245,245,245)); d=ImageDraw.Draw(blk)
    d.text((GAP,8),name,fill=(20,20,20),font=F)
    d.text((GAP+PW-90,14),'T5',fill=(90,90,90),font=f2); d.text((GAP*2+PW*2-190,14),'candidate A',fill=(150,40,40),font=f2)
    blk.paste(a,(GAP,LBL)); blk.paste(b,(GAP*2+PW,LBL)); blocks.append(blk)
W=blocks[0].size[0]; H=sum(b.size[1] for b in blocks)+60
sheet=Image.new('RGB',(W,H),(245,245,245)); d=ImageDraw.Draw(sheet)
d.text((GAP,14),'Taylor T5 detail pass: candidate A (code-painted + edit composite). Left = T5, right = candidate A.',fill=(20,20,20),font=f2)
y=50
for b in blocks: sheet.paste(b,(0,y)); y+=b.size[1]
sheet.save('../cand_A_crops.jpg',quality=92)
print(sheet.size)
