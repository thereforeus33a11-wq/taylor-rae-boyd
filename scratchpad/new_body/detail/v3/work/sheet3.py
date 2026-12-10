import numpy as np
from PIL import Image, ImageDraw
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail'
ims={'T5 (now)':Image.open(D+'/../tall5/T5.png').convert('RGB'),'E1 v3':Image.open(D+'/v3/eyes_E1.png').convert('RGB'),'E2 v3':Image.open(D+'/v3/eyes_E2.png').convert('RGB')}
box=(856,292,1072,376)
for k in ('E1','E2'):
    ims[f'{k} v3'].crop(box).resize(((box[2]-box[0])*4,(box[3]-box[1])*4),Image.LANCZOS).save(f'{D}/v3/eyes_{k}_4x.png',optimize=True)
W=864; rows=[]
def lab(im,t):
    d=ImageDraw.Draw(im); d.rectangle([0,0,8*len(t)+10,16],fill=(0,0,0)); d.text((5,3),t,fill=(255,255,255)); return im
for k,im in ims.items(): rows.append(lab(im.crop(box).resize((W,336),Image.LANCZOS),k+'  eyes 4x'))
# 2x faces and 1x faces side by side
f2=[lab(im.crop((840,262,1092,430)).resize((504,336),Image.LANCZOS),k+' 2x') for k,im in ims.items()]
f1=[lab(im.crop((800,200,1130,520)),k+' 1x') for k,im in ims.items()]
fig=[lab(im.resize((int(1936*900/2903),900),Image.LANCZOS).crop((150,0,450,300)).resize((300,300),Image.NEAREST),k+' 900px fig (head, nn 1x)') for k,im in ims.items()]
th=[lab(im.resize((int(1936*400/2903),400),Image.LANCZOS),k+' 400px') for k,im in ims.items()]
H=sum(r.size[1] for r in rows)+336+320+300+400+5*8
sheet=Image.new('RGB',(max(W,3*504+16,3*330+16),H),(255,255,255)); y=0
for r in rows: sheet.paste(r,(0,y)); y+=r.size[1]+8
for i,r in enumerate(f2): sheet.paste(r,(i*512,y))
y+=344
for i,r in enumerate(f1): sheet.paste(r,(i*338,y))
y+=328
for i,r in enumerate(fig): sheet.paste(r,(i*308,y))
y+=308
for i,r in enumerate(th): sheet.paste(r,(i*275,y))
sheet.save(f'{D}/v3/eyes_v3_sheet.jpg',quality=92)
print(sheet.size)
