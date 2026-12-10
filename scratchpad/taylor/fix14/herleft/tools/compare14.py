# python compare14.py v13_clothed v13_bare v14_clothed v14_bare outdir
import sys
from PIL import Image, ImageDraw, ImageFont
c13,b13,c14,b14,od=sys.argv[1:6]
I={k:Image.open(p).convert('RGB') for k,p in (('c13',c13),('b13',b13),('c14',c14),('b14',b14))}
try: FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26); FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
except Exception: FB=FS=ImageFont.load_default()
def whole(kind):
    A,B=I[kind+'13'],I[kind+'14']; x0,y0,x1,y1=560,40,1180,2440
    s=0.6; w=int((x1-x0)*s); h=int((y1-y0)*s)
    C=Image.new('RGB',(2*w+50,h+70),'white'); d=ImageDraw.Draw(C)
    d.text((10,8),'herleft %s: v13 (left) vs v14a (right)'%('clothed' if kind=='c' else 'bare'),fill='black',font=FB)
    C.paste(A.crop((x0,y0,x1,y1)).resize((w,h),Image.LANCZOS),(15,55)); C.paste(B.crop((x0,y0,x1,y1)).resize((w,h),Image.LANCZOS),(w+35,55))
    p='%s/compare_%s_v13_v14a.png'%(od,'clothed' if kind=='c' else 'bare'); C.save(p); print(p,C.size)
whole('c'); whole('b')
crops=[('face / nostril (both)', 'cb',(640,150,860,420),2),
       ('breast / areola (bare)', 'b',(640,520,800,660),3),
       ('collar / neckline', 'cb',(700,430,900,540),3),
       ('shoulder, back of arm (bare)', 'b',(840,440,1000,620),3),
       ('navel + piercing', 'cb',(640,840,720,950),4),
       ('waist / tuft', 'cb',(650,1010,760,1180),3),
       ('glove + cuff (clothed)', 'c',(800,1050,960,1260),2),
       ('buttock / crescent', 'cb',(900,1000,1060,1300),2),
       ('gluteal fold', 'cb',(930,1270,1000,1350),5),
       ('knee / far leg', 'cb',(740,1620,880,2160),2),
       ('feet / instep', 'cb',(630,2230,980,2400),2)]
rows=[]
for name,which,box,sc in crops:
    x0,y0,x1,y1=box; w=(x1-x0)*sc; h=(y1-y0)*sc
    tiles=[]
    for k in (['c'] if which=='c' else ['b'] if which=='b' else ['c','b']):
        for v in ('13','14'):
            tiles.append(('%s %s'%('clothed' if k=='c' else 'bare','v13' if v=='13' else 'v14a'),I[k+v].crop(box).resize((w,h),Image.LANCZOS if sc<3 else Image.NEAREST)))
    rows.append((name,tiles,w,h))
# split into pages of manageable height
pages=[[]]; acc=0
for r in rows:
    if acc+r[3]+50>2600 and pages[-1]: pages.append([]); acc=0
    pages[-1].append(r); acc+=r[3]+50
for pi,pg in enumerate(pages):
    Wt=max(len(t)*(w+12) for _,t,w,h in pg)+20; Ht=sum(h+50 for *_,h in pg)+20
    C=Image.new('RGB',(Wt,Ht),'white'); d=ImageDraw.Draw(C); y=10
    for name,tiles,w,h in pg:
        d.text((10,y),name,fill='black',font=FS); y+=24
        for i,(lab,im) in enumerate(tiles):
            C.paste(im,(10+i*(w+12),y)); d.text((14+i*(w+12),y+2),lab,fill=(200,0,0),font=FS)
        y+=h+26
    p='%s/compare_details_v13_v14a_%d.png'%(od,pi+1); C.save(p); print(p,C.size)
