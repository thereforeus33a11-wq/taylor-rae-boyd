# python compare.py out v12 v13 title  -> full images side by side at 0.5x + zoom strips (v12 over v13)
import sys
from PIL import Image, ImageDraw, ImageFont
out,a,b,title=sys.argv[1:5]
A=Image.open(a).convert('RGB'); B=Image.open(b).convert('RGB')
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
except Exception: F=f=ImageFont.load_default()
s=0.5; w,h=int(A.width*s),int(A.height*s)
crops=[('shoulder / chest',(640,440,1000,720)),('hip / buttock',(640,960,1160,1320)),('hand',(780,1120,980,1360)),('feet',(620,2240,990,2400))]
zw=520
zs=[]
for name,(x0,y0,x1,y1) in crops:
    sc=zw/(x1-x0); zh=int((y1-y0)*sc)
    za=A.crop((x0,y0,x1,y1)).resize((zw,zh),Image.LANCZOS); zb=B.crop((x0,y0,x1,y1)).resize((zw,zh),Image.LANCZOS)
    zs.append((name,za,zb))
colw=zw*2+30
H=max(h, sum(z[1].height+34 for z in zs))+70
C=Image.new('RGB',(w*2+40+colw,H),'white'); d=ImageDraw.Draw(C)
d.text((10,8),title,fill='black',font=F)
C.paste(A,(0,0)) if False else None
C.paste(A.resize((w,h),Image.LANCZOS),(10,60)); C.paste(B.resize((w,h),Image.LANCZOS),(w+30,60))
d.text((14,40),'v12',fill=(170,0,0),font=f); d.text((w+34,40),'v13',fill=(0,110,0),font=f)
x=w*2+40; y=60
for name,za,zb in zs:
    d.text((x,y-22),name+'  (left v12, right v13)',fill='black',font=f)
    C.paste(za,(x,y)); C.paste(zb,(x+zw+20,y)); y+=za.height+34
C.save(out)
print(out,C.size)
