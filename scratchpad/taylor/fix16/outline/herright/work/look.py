"""look.py IMG x0 y0 x1 y1 scale out [grid]  -> crop scaled with labelled grid; IMG may be 'a|b' for side by side"""
import sys
from PIL import Image, ImageDraw
args=sys.argv[1:]
imgs=args[0].split("|"); x0,y0,x1,y1=map(int,args[1:5]); s=float(args[5]); out=args[6]; g=int(args[7]) if len(args)>7 else 50
tiles=[]
for p in imgs:
    im=Image.open(p).convert("RGB").crop((x0,y0,x1,y1))
    im=im.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.NEAREST if s>=2 else Image.LANCZOS)
    d=ImageDraw.Draw(im)
    if g>0:
        for x in range((x0//g+1)*g,x1,g):
            X=(x-x0)*s; d.line([(X,0),(X,im.height)],fill=(255,0,255) if x%100==0 else (0,200,255),width=1); d.text((X+2,2),str(x),fill=(255,0,0))
        for y in range((y0//g+1)*g,y1,g):
            Y=(y-y0)*s; d.line([(0,Y),(im.width,Y)],fill=(255,0,255) if y%100==0 else (0,200,255),width=1); d.text((2,Y+2),str(y),fill=(255,0,0))
    tiles.append(im)
Wt=sum(t.width for t in tiles)+6*(len(tiles)-1); H=max(t.height for t in tiles)
o=Image.new("RGB",(Wt,H),(255,255,255)); x=0
for t in tiles: o.paste(t,(x,0)); x+=t.width+6
o.save(out)
