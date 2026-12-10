import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
OUT=SCR+'/fix16/outline/front/review_r0_hunt/tiles/'
def load(p): return Image.open(p).convert('RGB')
def sheet(kind, x0,y0,w,h,scale=2,name=None, mark=True):
    a=load(f'{SCR}/fix14/front/{kind}_v14.png'); b=load(f'{SCR}/fix16/outline/front/{kind}_v16outline.png')
    m=np.array(Image.open(f'{SCR}/fix16/outline/front/{kind}_outline_change_mask.png'))>0
    box=(x0,y0,x0+w,y0+h)
    ca=a.crop(box).resize((w*scale,h*scale),Image.NEAREST)
    cb=b.crop(box).resize((w*scale,h*scale),Image.NEAREST)
    # thin strip showing change mask under v16
    mm=Image.fromarray((m[y0:y0+h,x0:x0+w]*255).astype(np.uint8)).resize((w*scale,h*scale),Image.NEAREST)
    pad=8; lab=18
    S=Image.new('RGB',(w*scale*2+pad,h*scale+lab),'white')
    S.paste(ca,(0,lab)); S.paste(cb,(w*scale+pad,lab))
    d=ImageDraw.Draw(S)
    d.text((4,2),f'{kind} v14  x{x0}-{x0+w} y{y0}-{y0+h}  grid=50px',fill='black')
    d.text((w*scale+pad+4,2),f'{kind} v16outline',fill='black')
    # grid ticks every 50 src px
    for X in range((x0//50+1)*50, x0+w, 50):
        for off in (0,w*scale+pad):
            xx=off+(X-x0)*scale; d.line([(xx,lab),(xx,lab+6)],fill=(0,160,0)); d.line([(xx,lab+h*scale-6),(xx,lab+h*scale)],fill=(0,160,0))
            d.text((xx+2,lab+h*scale-14),str(X),fill=(0,120,0))
    for Y in range((y0//50+1)*50, y0+h, 50):
        for off in (0,w*scale+pad):
            yy=lab+(Y-y0)*scale; d.line([(off,yy),(off+6,yy)],fill=(0,160,0)); d.line([(off+w*scale-6,yy),(off+w*scale,yy)],fill=(0,160,0))
            d.text((off+8,yy-6),str(Y),fill=(0,120,0))
    nm=name or f'{kind}_{x0}_{y0}.png'
    S.save(OUT+nm); return OUT+nm
if __name__=='__main__':
    kind=sys.argv[1]; x0,y0,w,h=map(int,sys.argv[2:6]); sc=int(sys.argv[6]) if len(sys.argv)>6 else 2
    nm=sys.argv[7] if len(sys.argv)>7 else None
    print(sheet(kind,x0,y0,w,h,sc,nm))
