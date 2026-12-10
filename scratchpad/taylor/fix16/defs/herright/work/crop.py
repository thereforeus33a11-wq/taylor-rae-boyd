import sys
from PIL import Image, ImageDraw
# usage: crop.py out.png scale x0 y0 x1 y1 img1 [img2 ...]  ; grid ticks every 20px
out=sys.argv[1]; s=float(sys.argv[2]); x0,y0,x1,y1=map(int,sys.argv[3:7]); imgs=sys.argv[7:]
tiles=[]
for p in imgs:
    im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1))
    im=im.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS if s<2 else Image.NEAREST)
    d=ImageDraw.Draw(im)
    for gx in range((x0//20+1)*20,x1,20):
        L=6 if gx%100 else 14
        d.line([((gx-x0)*s,0),((gx-x0)*s,L)],fill=(0,0,255))
        if gx%100==0: d.text(((gx-x0)*s+2,2),str(gx),fill=(0,0,255))
    for gy in range((y0//20+1)*20,y1,20):
        L=6 if gy%100 else 14
        d.line([(0,(gy-y0)*s),(L,(gy-y0)*s)],fill=(0,0,255))
        if gy%100==0: d.text((2,(gy-y0)*s+2),str(gy),fill=(0,0,255))
    tiles.append(im)
W=sum(t.width for t in tiles)+4*(len(tiles)-1); H=max(t.height for t in tiles)
o=Image.new('RGB',(W,H),(255,255,255)); x=0
for t in tiles: o.paste(t,(x,0)); x+=t.width+4
o.save(out)
