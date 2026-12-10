import numpy as np
from PIL import Image, ImageDraw
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
O=R+'fix16/chest/review_B_crossview/'
I=lambda p: Image.open(R+p).convert('RGB')
sb=np.asarray(I('fix14/herleft/bare_v14.png')).astype(int); rb=np.asarray(I('fix14/herright/bare_v14.png')).astype(int)
d=np.abs(rb[:,::-1]-sb).sum(2); ys,xs=np.where(d>30); print('herright vs mirrored herleft differing px',len(ys), (ys.min(),ys.max(),xs.min(),xs.max()) if len(ys) else None)
nb=np.asarray(I('fix16/chest/B/bare_v16chest.png')).astype(int)
sub=nb[500:680,640:961]; dd=np.abs(sub-sub[:,::-1]).sum(2); ys,xs=np.where(dd>30); print('nb asym px', len(ys), ys.min()+500,ys.max()+500,xs.min()+640,xs.max()+640)
ob=np.asarray(I('fix14/front/bare_v14.png')).astype(int)
sub=ob[500:680,640:961]; dd=np.abs(sub-sub[:,::-1]).sum(2); ys,xs=np.where(dd>30); print('ob asym px', len(ys))
# torso overview sheet: rows front 380-760 ; side rows (front-5.187)
def crop(p,x0,y0,x1,y1): return I(p).crop((x0,y0,x1,y1))
H=380
panels=[('front v14 bare',crop('fix14/front/bare_v14.png',560,390,1040,770)),
('front B bare',crop('fix16/chest/B/bare_v16chest.png',560,390,1040,770)),
('side L bare',crop('fix14/herleft/bare_v14.png',520,385,900,765)),
('back bare',crop('fix14/back/bare_v14.png',596,385,1076,765)),
]
panels2=[('front v14 clothed',crop('fix14/front/clothed_v14.png',560,390,1040,770)),
('front B clothed',crop('fix16/chest/B/clothed_v16chest.png',560,390,1040,770)),
('side L clothed',crop('fix14/herleft/clothed_v14.png',520,385,900,765)),
('back clothed',crop('fix14/back/clothed_v14.png',596,385,1076,765)),
]
for name,P in [('ov_bare',panels),('ov_clothed',panels2)]:
    W=sum(p.width for _,p in P)+10*len(P)
    S=Image.new('RGB',(W,H+20),'white'); dr=ImageDraw.Draw(S); x=0
    for t,p in P:
        S.paste(p,(x,20)); dr.text((x+4,4),t,fill='black'); x+=p.width+10
    # level lines (front px) y_f -> panel y = y_f-390+20
    for yf,c in [(535,'blue'),(581,'magenta'),(651,'purple')]:
        dr.line((0,yf-390+20,W,yf-390+20),fill=c)
    S.save(O+name+'.png')
