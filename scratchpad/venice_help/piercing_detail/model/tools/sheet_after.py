# Build model/crops_after.png: the same x6 labelled crops as spec/crops_before.png, BEFORE | AFTER side by side,
# each with 2x and 1x insets (before over after). Reads canon + front_detailed.png; writes only under model/.
import sys, json; sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import *
from PIL import ImageDraw, ImageFont
SRC=sys.argv[1] if len(sys.argv)>1 else M+'/front_detailed.png'
OUT=sys.argv[2] if len(sys.argv)>2 else M+'/crops_after.png'
NOTES=json.load(open(M+'/tools/notes.json')) if len(sys.argv)<=3 else {}
A=Image.open(CANON).convert('RGB'); B=Image.open(SRC).convert('RGB')
F=lambda s,b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
fT,fB,fS=F(22,True),F(14,True),F(13)
BG=(30,28,32); FG=(235,232,236); DIM=(170,165,172); ACC=(255,196,90)
P=[(1,'Septum ring (centre)',(816,416,860,450)),(2,'Brow barbell (his L, img-right)',(907,300,935,338)),
   (3,'Vampire bite (his R, img-left)',(811,456,837,482)),(4,'Vampire bite (his L, img-right)',(844,453,870,479)),
   (5,'Upper helix ball (his L)',(988,347,1014,373)),(6,'Mid helix hoop (his L)',(980,372,1012,402)),
   (7,'Lobe hoop (his L)',(944,404,978,448)),(8,'Rim hoop (his R, img-left)',(678,396,708,428)),
   (9,'Lobe hoop (his R, img-left)',(714,428,750,464)),(10,'Navel barbell + skull (centre)',(796,958,882,1014))]
Z=6; pad=14
def tile(n,title,b):
    w,h=b[2]-b[0],b[3]-b[1]; z=Z if n!=10 else 5
    a6=A.crop(b).resize((w*z,h*z),Image.LANCZOS); b6=B.crop(b).resize((w*z,h*z),Image.LANCZOS)
    for im in (a6,b6):
        d=ImageDraw.Draw(im); d.rectangle((6,im.height-12,6+5*z,im.height-8),fill=(255,255,255),outline=(0,0,0))
    a2=A.crop(b).resize((w*2,h*2),Image.LANCZOS); b2=B.crop(b).resize((w*2,h*2),Image.LANCZOS)
    a1=A.crop(b); b1=B.crop(b)
    lines=NOTES.get(str(n),[])
    lab_h=22+16*max(1,len(lines))+8
    iw=w*2*2+6
    T=Image.new('RGB',(a6.width*2+8+12+iw, max(a6.height, h*2+h+40)+20+lab_h),BG); d=ImageDraw.Draw(T)
    d.text((2,0),'before',fill=DIM,font=fS); d.text((a6.width+10,0),'after',fill=ACC,font=fS)
    T.paste(a6,(0,18)); T.paste(b6,(a6.width+8,18))
    ix=a6.width*2+8+12
    T.paste(a2,(ix,18)); T.paste(b2,(ix+w*2+6,18)); d.text((ix,18+h*2+2),'2x  before | after',fill=DIM,font=fS)
    T.paste(a1,(ix,18+h*2+20)); T.paste(b1,(ix+w*2+6,18+h*2+20)); d.text((ix,18+h*3+22),'1x',fill=DIM,font=fS)
    ly=18+max(a6.height,h*3+40)+6
    d.text((0,ly),'#%d  %s'%(n,title),fill=ACC,font=fB)
    for k,s in enumerate(lines): d.text((0,ly+20+k*16),s,fill=FG if k==0 else DIM,font=fS)
    return T
tiles={n:tile(n,t,b) for n,t,b in P}
rows=[[1,2,3,4],[5,6,7,8],[9,10]]
W_=max(sum(tiles[n].width+pad for n in r) for r in rows)+pad
H=56+sum(max(tiles[n].height for n in r)+pad for r in rows)+40
S=Image.new('RGB',(W_,H),BG); d=ImageDraw.Draw(S)
d.text((pad,14),'Taylor Rae Boyd - piercings on the canon front, BEFORE | AFTER (x6 crops; insets: 2x and 1x actual size)',fill=FG,font=fT)
y=56
for r in rows:
    x=pad
    for n in r: S.paste(tiles[n],(x,y)); x+=tiles[n].width+pad
    y+=max(tiles[n].height for n in r)+pad
d.text((pad,y),'Canon pixels (1664 x 2496). Scale bar = 5 canon px. Light: soft key from the front-above, a touch from image-left (his right). Outside each piece\'s mask the image is pixel-identical to the canon.',fill=DIM,font=fS)
S.save(OUT,optimize=True); print(OUT,S.size)
