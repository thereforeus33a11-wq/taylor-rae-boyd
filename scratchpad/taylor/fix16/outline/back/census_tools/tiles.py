import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/'
O='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/back/census/'
try:
    F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
except Exception:
    F=ImageFont.load_default()
def tile(im,x0,y0,w,h,s,tickstep=20,label=''):
    c=im.crop((x0,y0,x0+w,y0+h)).resize((w*s,h*s),Image.NEAREST)
    M=34
    out=Image.new('RGB',(w*s+M,h*s+M+16),(255,255,255))
    out.paste(c,(M,M+16))
    d=ImageDraw.Draw(out)
    d.text((2,1),label+' x%d-%d y%d-%d'%(x0,x0+w,y0,y0+h),fill=(0,0,160),font=F)
    for X in range((x0//tickstep+1)*tickstep,x0+w,tickstep):
        px=M+(X-x0)*s
        big=X%100==0
        d.line([(px,M+16-(8 if big else 4)),(px,M+16)],fill=(200,0,0) if big else (0,0,0))
        if X%(tickstep*2)==0: d.text((px-12,M+16-22),str(X),fill=(0,0,0),font=F)
    for Y in range((y0//tickstep+1)*tickstep,y0+h,tickstep):
        py=M+16+(Y-y0)*s
        big=Y%100==0
        d.line([(M-(8 if big else 4),py),(M,py)],fill=(200,0,0) if big else (0,0,0))
        if Y%(tickstep*2)==0: d.text((0,py-7),str(Y),fill=(0,0,0),font=F)
    return out
def sheet(tiles,cols,path):
    w=max(t.width for t in tiles); h=max(t.height for t in tiles)
    rows=(len(tiles)+cols-1)//cols
    S=Image.new('RGB',(cols*w+(cols-1)*6,rows*h+(rows-1)*6),(80,80,80))
    for i,t in enumerate(tiles):
        S.paste(t,((i%cols)*(w+6),(i//cols)*(h+6)))
    S.save(path)
if __name__=='__main__':
    pass
