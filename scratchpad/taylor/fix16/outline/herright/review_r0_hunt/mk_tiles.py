import sys
from PIL import Image, ImageDraw
import numpy as np
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
HR=SCR+'/fix16/outline/herright'
OUT=HR+'/review_r0_hunt/tiles'
def tile(kind,x0,y0,w,h,s=2,name=None,mark=True):
    a=Image.open(f'{SCR}/fix14/herright/{kind}_v14.png').convert('RGB')
    b=Image.open(f'{HR}/{kind}_v16outline.png').convert('RGB')
    m=np.array(Image.open(f'{HR}/{kind}_outline_change_mask.png'))>0
    box=(x0,y0,x0+w,y0+h)
    A=a.crop(box).resize((w*s,h*s),Image.NEAREST)
    B=b.crop(box).resize((w*s,h*s),Image.NEAREST)
    out=Image.new('RGB',(2*w*s+12,h*s+18),(255,255,255))
    out.paste(A,(0,18)); out.paste(B,(w*s+12,18))
    d=ImageDraw.Draw(out)
    d.text((2,2),f'{kind} v14 box {x0},{y0}-{x0+w},{y0+h} x{s}',fill=(0,0,0))
    d.text((w*s+14,2),f'v16  ticks every 20px',fill=(0,0,0))
    # ticks
    for X in range((x0//20+1)*20,x0+w,20):
        px=(X-x0)*s
        for off in (0,w*s+12):
            d.line([(off+px,18),(off+px,18+ (8 if X%100==0 else 4))],fill=(255,0,0))
    for Y in range((y0//20+1)*20,y0+h,20):
        py=(Y-y0)*s+18
        for off in (0,w*s+12):
            d.line([(off,py),(off+(8 if Y%100==0 else 4),py)],fill=(255,0,0))
    out.save(f'{OUT}/{name or f"{kind}_{x0}_{y0}"}.png')
if __name__=='__main__':
    kind=sys.argv[1]; x0,y0,w,h=map(int,sys.argv[2:6]); s=int(sys.argv[6]) if len(sys.argv)>6 else 2
    nm=sys.argv[7] if len(sys.argv)>7 else None
    tile(kind,x0,y0,w,h,s,nm)
