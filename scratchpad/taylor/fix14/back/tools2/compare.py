# v13 vs v14 compare images (labelled).
import sys
from PIL import Image, ImageDraw
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14'
def lab(im,t):
    c=Image.new('RGB',(im.width,im.height+22),'white'); c.paste(im,(0,22)); ImageDraw.Draw(c).text((6,5),t,fill='black'); return c
def row(ims,gap=10):
    W=sum(i.width for i in ims)+gap*(len(ims)-1); H=max(i.height for i in ims)
    r=Image.new('RGB',(W,H),'white'); x=0
    for i in ims: r.paste(i,(x,0)); x+=i.width+gap
    return r
def col(ims,gap=10):
    W=max(i.width for i in ims); H=sum(i.height for i in ims)+gap*(len(ims)-1)
    r=Image.new('RGB',(W,H),'white'); y=0
    for i in ims: r.paste(i,(0,y)); y+=i.height+gap
    return r
V={('bare','v13'):D+'/../fix13/back/bare_v13.png',('clothed','v13'):D+'/../fix13/back/clothed_v13.png',
   ('bare','v14'):D+'/back/bare_v14.png',('clothed','v14'):D+'/back/clothed_v14.png'}
I={k:Image.open(v).convert('RGB') for k,v in V.items()}
# full, half size
for t in ('bare','clothed'):
    ims=[lab(I[(t,v)].crop((360,0,1304,2496)).resize((472,1248),Image.LANCZOS),f'{t} {v}') for v in ('v13','v14')]
    row(ims).save(D+f'/back/compare_{t}_v13_v14.png')
DET=dict(
 butt=[('bare',(560,1110,900,1270),1),('clothed',(560,1110,900,1270),1)],
 butt2x=[('bare',(580,840,1060,1260),2),('clothed',(580,840,1060,1260),2)],
 crotch=[('bare',(770,890,1190,1320),4),('clothed',(770,890,1190,1320),4)],
 feet=[('bare',(590,1070,2280,2410),2),('clothed',(590,1070,2280,2445),2)],
 hands=[('bare',(400,520,1080,1310),3),('bare',(1140,1270,1080,1310),3),('clothed',(400,520,1080,1310),3)],
 upper=[('bare',(560,1110,420,740),2),('bare',(640,1060,820,1000),2)],
)
for name,items in DET.items():
    rows=[]
    for t,(x0,x1,y0,y1),s in items:
        ims=[lab(I[(t,v)].crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST if s>1 else Image.LANCZOS),f'{t} {v}  x{x0}-{x1} y{y0}-{y1}  {s}x') for v in ('v13','v14')]
        rows.append(row(ims))
    col(rows).save(D+f'/back/compare_details_{name}_v13_v14.png')
print('ok')
