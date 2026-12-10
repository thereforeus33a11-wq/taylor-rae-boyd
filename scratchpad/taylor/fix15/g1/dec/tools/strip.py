# crown-aligned side-by-side crops of the frozen v14 inputs (read-only)
import sys
from PIL import Image, ImageDraw, ImageFont
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/'
CROWN={'front':78,'back':77,'herleft':89}
def strip(kind, r0, r1, xr, out, scale=1.0, step=20):
    # xr: dict view->(x0,x1)
    tiles=[]
    for v,(x0,x1) in xr.items():
        im=Image.open(f'{B}{v}/{kind}_v14clean.png').convert('RGB')
        c=CROWN[v]
        t=im.crop((x0,c+r0,x1,c+r1))
        tiles.append((v,t))
    W=sum(t.width for _,t in tiles)+60+10*len(tiles); H=r1-r0
    S=Image.new('RGB',(W,H+20),(255,255,255))
    d=ImageDraw.Draw(S)
    x=60
    for v,t in tiles:
        S.paste(t,(x,20)); d.text((x+3,3),v,fill=(0,0,0)); x+=t.width+10
    for r in range((r0//step)*step, r1+1, step):
        if r<r0: continue
        yy=20+r-r0
        col=(255,0,0) if r%100==0 else (0,120,255)
        d.line([(0,yy),(W,yy)],fill=col,width=1)
        d.text((2,yy-10),str(r),fill=col)
    if scale!=1.0:
        S=S.resize((int(S.width*scale),int(S.height*scale)),Image.LANCZOS)
    S.save(out)
if __name__=='__main__':
    pass
