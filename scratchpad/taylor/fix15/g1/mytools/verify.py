# verify.py LANDMARKS PANEL OUT : zoom tiles around each landmark with a crosshair (read-only on the sources)
import json, sys
from PIL import Image, ImageDraw, ImageFont
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
L=json.load(open(sys.argv[1])); k=sys.argv[2]; P=L[k]
im=Image.open(U+P['src']).convert('RGB')
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
names=[n for n in P if isinstance(P[n],list) and len(P[n])==2]
R=int(sys.argv[4]) if len(sys.argv)>4 else 45; Z=3; T=2*R*Z
cols=4; rows=(len(names)+cols-1)//cols
sheet=Image.new('RGB',(cols*T,rows*(T+18)),'white'); d=ImageDraw.Draw(sheet)
for i,n in enumerate(names):
    x,y=P[n]; t=im.crop((x-R,y-R,x+R,y+R)).resize((T,T),Image.NEAREST); dt=ImageDraw.Draw(t)
    c=T//2; dt.line([(0,c),(T,c)],fill=(255,0,255),width=1); dt.line([(c,0),(c,T)],fill=(255,0,255),width=1)
    dt.ellipse([c-4,c-4,c+4,c+4],outline=(0,255,0),width=2)
    ox,oy=(i%cols)*T,(i//cols)*(T+18); sheet.paste(t,(ox,oy+18)); d.text((ox+3,oy+1),f'{k} {n} ({x},{y})',fill=(0,0,0),font=F)
sheet.save(sys.argv[3]); print(sys.argv[3],sheet.size)
