"""crop.py OUT.png SCALE x0 y0 x1 y1 IMG [IMG...]  -> side-by-side crops (nearest), labels on top"""
import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; s=float(sys.argv[2]); x0,y0,x1,y1=map(int,sys.argv[3:7]); imgs=sys.argv[7:]
w=int((x1-x0)*s); h=int((y1-y0)*s)
sheet=Image.new('RGB',(len(imgs)*(w+6),h+16),(30,30,30)); d=ImageDraw.Draw(sheet)
for i,p in enumerate(imgs):
    im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1)).resize((w,h),Image.NEAREST if s>=2 else Image.LANCZOS)
    sheet.paste(im,(i*(w+6),16)); d.text((i*(w+6)+2,2),p.split('/')[-1][:40],fill=(255,255,0))
sheet.save(out)
