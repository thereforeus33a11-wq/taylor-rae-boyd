import sys
from PIL import Image, ImageDraw
# python sbs.py kind(bare|clothed) out x0 y0 x1 y1 scale step [maskoverlay 0/1]
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
k,out=sys.argv[1],sys.argv[2]; x0,y0,x1,y1=map(int,sys.argv[3:7]); sc=int(sys.argv[7]); st=int(sys.argv[8])
mo=len(sys.argv)>9 and sys.argv[9]=='1'
a=Image.open(R+f'fix14/front/{k}_v14.png').convert('RGB')
b=Image.open(R+f'fix16/chest/B/{k}_v16chest.png').convert('RGB')
def panel(im, title, edge=False):
    c=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    P=Image.new('RGB',(c.width+36,c.height+30),'white'); P.paste(c,(36,30)); d=ImageDraw.Draw(P)
    d.text((40,2),title,fill='black')
    if edge:
        import numpy as np
        from scipy import ndimage as ndi
        m=np.asarray(Image.open(R+'fix16/chest/B/mask.png').convert('L'))[y0:y1,x0:x1]>0
        e=m & ~ndi.binary_erosion(m)
        ys,xs=np.nonzero(e)
        for yy,xx in zip(ys,xs):
            d.rectangle([36+xx*sc+sc//2-1,30+yy*sc+sc//2-1,36+xx*sc+sc//2,30+yy*sc+sc//2],fill=(0,255,0))
    for x in range((x0//st+1)*st,x1,st):
        X=36+(x-x0)*sc; d.line([(X,26),(X,30)],fill=(255,0,255)); d.text((X+1,14),str(x),fill='black')
        d.line([(X,30),(X,P.height)],fill=(0,170,255) if x%50 else (255,0,255))
    for y in range((y0//st+1)*st,y1,st):
        Y=30+(y-y0)*sc; d.text((1,Y-5),str(y),fill='black')
        d.line([(36,Y),(P.width,Y)],fill=(0,170,255) if y%50 else (255,0,255))
    return P
A=panel(a,'v14 '+k); B=panel(b,'B '+k, mo)
import os
if os.environ.get('V'):
    O=Image.new('RGB',(A.width,A.height*2+10),'white'); O.paste(A,(0,0)); O.paste(B,(0,A.height+10))
else:
    O=Image.new('RGB',(A.width*2+10,A.height),'white'); O.paste(A,(0,0)); O.paste(B,(A.width+10,0))
O.save(out)
