import numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'
im={}
for k in ['bare','clothed']:
    im[('v14',k)]=Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGB')
    im[('v16',k)]=Image.open(f'{H}/{k}_v16defs.png').convert('RGB')
m=(np.array(Image.open(f'{H}/bare_defs_mask.png'))>0)|(np.array(Image.open(f'{H}/clothed_defs_mask.png'))>0)
md=cv2.dilate(m.astype(np.uint8),np.ones((41,41),np.uint8))
lab,n=ndi.label(md)
boxes=[]
for sl in ndi.find_objects(lab):
    y0,y1=sl[0].start,sl[0].stop; x0,x1=sl[1].start,sl[1].stop
    # shrink back by the dilation, keep 12 px margin
    sub=m[y0:y1,x0:x1]; ys,xs=np.nonzero(sub)
    bx0,by0,bx1,by1=x0+xs.min()-12,y0+ys.min()-12,x0+xs.max()+13,y0+ys.max()+13
    boxes.append((bx0,by0,bx1,by1))
boxes.sort(key=lambda b:b[1])
names={}
S=2
panels=[]
for i,(x0,y0,x1,y1) in enumerate(boxes):
    w,h=(x1-x0)*S,(y1-y0)*S
    row=Image.new('RGB',(4*w+3*4,h+16),(24,24,24)); d=ImageDraw.Draw(row)
    for j,(v,k) in enumerate([('v14','bare'),('v16','bare'),('v14','clothed'),('v16','clothed')]):
        c=im[(v,k)].crop((x0,y0,x1,y1)).resize((w,h),Image.NEAREST)
        row.paste(c,(j*(w+4),16)); d.text((j*(w+4)+2,2),f'{"v14" if v=="v14" else "v16defs"} {k}',fill=(255,220,80))
    panels.append((f'#{i+1} box x{x0}-{x1} y{y0}-{y1} (2x nearest)',row))
# pack into columns of max height
maxH=2600; cols=[]; cur=[]; ch=0
for t,p in panels:
    if ch+p.height+20>maxH and cur: cols.append(cur); cur=[]; ch=0
    cur.append((t,p)); ch+=p.height+20
if cur: cols.append(cur)
colW=[max(p.width for t,p in c) for c in cols]
W=sum(colW)+16*(len(cols)+1); Hh=max(sum(p.height+20 for t,p in c) for c in cols)+30
out=Image.new('RGB',(W,Hh),(16,16,16)); d=ImageDraw.Draw(out)
d.text((8,6),'herright v14 vs v16defs (fix16/defs, DECISIONS O). Every changed region, bare and clothed, 2x nearest neighbour.',fill=(255,255,255))
x=16
for c,cw in zip(cols,colW):
    y=26
    for t,p in c:
        d.text((x,y),t,fill=(200,200,200)); out.paste(p,(x,y+12)); y+=p.height+20
    x+=cw+16
out.save(f'{H}/sheet_herright.png'); print(out.size, len(boxes), boxes)
