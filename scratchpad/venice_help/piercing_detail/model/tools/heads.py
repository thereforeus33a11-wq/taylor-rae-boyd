# head_1x.png (before | after at 1x) and head_2x.png (before | after at 2x, i.e. how the phone shows 1x data at ~1.9x)
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import *
from PIL import ImageDraw, ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
A=Image.open(CANON).convert('RGB'); B=Image.open(M+'/front_detailed.png').convert('RGB')
box=(650,250,1050,520)
for z,name in [(1,'head_1x.png'),(2,'head_2x.png')]:
    a=A.crop(box); b=B.crop(box)
    if z>1: a=a.resize((a.width*z,a.height*z),Image.LANCZOS); b=b.resize((b.width*z,b.height*z),Image.LANCZOS)
    S=Image.new('RGB',(a.width*2+8,a.height+20),(30,28,32)); S.paste(a,(0,20)); S.paste(b,(a.width+8,20))
    d=ImageDraw.Draw(S); d.text((4,3),'before (%dx)'%z,fill=(170,165,172),font=F); d.text((a.width+12,3),'after (%dx)'%z,fill=(255,196,90),font=F)
    S.save(M+'/'+name,optimize=True); print(name,S.size)
