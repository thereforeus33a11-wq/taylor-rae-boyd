import sys
from PIL import Image, ImageDraw
# usage: crop.py out.png scale x0 y0 x1 y1 img1 [img2 ...]  (grid ticks every 10 px optional)
out=sys.argv[1]; s=float(sys.argv[2]); x0,y0,x1,y1=map(int,sys.argv[3:7]); imgs=sys.argv[7:]
tiles=[]
for p in imgs:
    im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1))
    im=im.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.NEAREST if s>=2 else Image.LANCZOS)
    d=ImageDraw.Draw(im)
    # ticks every 10px on borders
    for x in range((x0//10+1)*10,x1,10):
        X=(x-x0)*s; L=8 if x%50==0 else 3
        d.line([(X,0),(X,L)],fill=(0,0,255)); d.line([(X,im.height-1),(X,im.height-1-L)],fill=(0,0,255))
        if x%50==0: d.text((X+2,8),str(x),fill=(0,0,255))
    for y in range((y0//10+1)*10,y1,10):
        Y=(y-y0)*s; L=8 if y%50==0 else 3
        d.line([(0,Y),(L,Y)],fill=(0,0,255)); d.line([(im.width-1,Y),(im.width-1-L,Y)],fill=(0,0,255))
        if y%50==0: d.text((10,Y+2),str(y),fill=(0,0,255))
    tiles.append(im)
W=sum(t.width for t in tiles)+6*(len(tiles)-1); H=max(t.height for t in tiles)
o=Image.new('RGB',(W,H),'white'); x=0
for t in tiles: o.paste(t,(x,0)); x+=t.width+6
o.save(out)
