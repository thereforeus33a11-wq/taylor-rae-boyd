import numpy as np
from PIL import Image, ImageDraw, ImageFont
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
OX,OY,S=704,56,4
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26)
FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
srcs=[('T5 (current)',D+'detail/E/t5_head4x.png',D+'tall5/T5.png'),
      ('E1 detail',D+'detail/eyes_E1_head4x.png',D+'detail/eyes_E1.png'),
      ('E2 his look',D+'detail/eyes_E2_head4x.png',D+'detail/eyes_E2.png')]
x0,x1,y0,y1=858,1066,300,370
strips=[];heads=[];figs=[];thumbs=[]
for lab,h4,full in srcs:
    a=Image.open(h4).convert('RGB'); f=Image.open(full).convert('RGB')
    strips.append(a.crop(((x0-OX)*S,(y0-OY)*S,(x1-OX)*S,(y1-OY)*S)))
    hc=f.crop((790,200,1110,470)); heads.append(hc.resize((640,540),Image.LANCZOS))  # 2x head
    figs.append(f.resize((int(1936*900/2903),900),Image.LANCZOS))
    thumbs.append(f.resize((int(1936*400/2903),400),Image.LANCZOS))
W=strips[0].size[0]; pad=20
# section 1: 4x strips stacked
rowsH=sum(s.size[1]+50 for s in strips)
# section 2: heads 2x + figures + thumbs side by side per variant
colW=max(640,figs[0].size[0])+pad
sec2H=50+540+pad+900+pad+400+pad
Wt=max(W+2*pad,3*colW+pad)
out=Image.new('RGB',(Wt,60+rowsH+sec2H+40),(245,244,240)); d=ImageDraw.Draw(out)
d.text((pad,12),'Eyes draft: T5 vs E1 (detail) vs E2 (his look). Eye regions only; all other pixels = T5. 4x strips, x 858-1066 / y 300-370',font=F,fill=(20,20,20))
y=60
for (lab,_,_),s in zip(srcs,strips):
    d.text((pad,y+8),lab+'  (4x)',font=FB,fill=(140,20,20)); out.paste(s,(pad,y+50)); y+=s.size[1]+50
y+=10
for i,(lab,_,_) in enumerate(srcs):
    x=pad+i*colW
    d.text((x,y+8),lab,font=FB,fill=(140,20,20))
    out.paste(heads[i],(x,y+50)); d.text((x+4,y+52),'2x head',font=F,fill=(0,160,0))
    out.paste(figs[i],(x,y+50+540+pad)); d.text((x+4,y+50+540+pad+2),'full figure 900px',font=F,fill=(0,160,0))
    out.paste(thumbs[i],(x,y+50+540+pad+900+pad)); d.text((x+4,y+50+540+pad+900+pad+2),'400px',font=F,fill=(0,160,0))
out.save(D+'detail/eyes_sheet_draft.jpg',quality=90)
print(out.size)
