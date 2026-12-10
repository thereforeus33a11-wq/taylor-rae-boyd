# Quick review strip: per piece, canon x6 | detailed x6 | 2x pair | 1x pair. Writes work/_rev.png
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import *
from PIL import ImageDraw
BOX={1:(816,416,860,450),2:(907,300,935,338),3:(811,456,837,482),4:(844,453,870,479),5:(988,347,1014,373),
     6:(980,372,1012,402),7:(944,404,978,448),8:(678,396,708,428),9:(714,428,750,464),10:(796,958,882,1014)}
ids=[int(a) for a in sys.argv[2].split(',')] if len(sys.argv)>2 else list(BOX)
src=sys.argv[1] if len(sys.argv)>1 else M+'/front_detailed.png'
A=Image.open(CANON).convert('RGB'); B=Image.open(src).convert('RGB')
Z=6; tiles=[]
for i in ids:
    b=BOX[i]; w,h=b[2]-b[0],b[3]-b[1]
    z=Z if i!=10 else 4
    a6=A.crop(b).resize((w*z,h*z),Image.LANCZOS); b6=B.crop(b).resize((w*z,h*z),Image.LANCZOS)
    a2=A.crop(b).resize((w*2,h*2),Image.LANCZOS); b2=B.crop(b).resize((w*2,h*2),Image.LANCZOS)
    a1=A.crop(b); b1=B.crop(b)
    T=Image.new('RGB',(a6.width*2+w*4+40,max(a6.height,h*3+20)),(30,28,32))
    T.paste(a6,(0,0)); T.paste(b6,(a6.width+6,0))
    x=a6.width*2+16; T.paste(a2,(x,0)); T.paste(b2,(x+w*2+4,0)); T.paste(a1,(x,h*2+8)); T.paste(b1,(x+w*2+4,h*2+8))
    ImageDraw.Draw(T).text((4,2),'#%d'%i,fill=(255,200,90))
    tiles.append(T)
H=sum(t.height+6 for t in tiles); Wd=max(t.width for t in tiles)
S=Image.new('RGB',(Wd,H),(30,28,32)); y=0
for t in tiles: S.paste(t,(0,y)); y+=t.height+6
S.save(M+'/work/_rev.png'); print(S.size)
