"""lk.py NAME x0 y0 x1 y1 scale [srcs...]  srcs: v14b v14c v16b v16c r1b r1c hlb hlc (herleft mirrored) or paths"""
import sys, numpy as np
from PIL import Image, ImageDraw
SCR="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
H=SCR+"/fix16/outline/herright"
SRC={"v14b":SCR+"/fix14/herright/bare_v14.png","v14c":SCR+"/fix14/herright/clothed_v14.png",
     "v16b":H+"/bare_v16outline.png","v16c":H+"/clothed_v16outline.png",
     "r1b":H+"/r1/state/cur_bare.png","r1c":H+"/r1/state/cur_clothed.png",
     "hl1b":SCR+"/fix16/outline/herleft/r1/state/post_bare.png","hl1c":SCR+"/fix16/outline/herleft/r1/state/post_clothed.png",
     "hlb":SCR+"/fix16/outline/herleft/bare_v16outline.png","hlc":SCR+"/fix16/outline/herleft/clothed_v16outline.png"}
a=sys.argv[1:]; name=a[0]; x0,y0,x1,y1=map(int,a[1:5]); s=float(a[5]); srcs=a[6:] or ["v14b","v16b"]
g=int(__import__('os').environ.get("G","10" if s>=4 else "50"))
tiles=[]
for p in srcs:
    path=SRC.get(p,p); im=Image.open(path).convert("RGB")
    if p.startswith("hl"):
        im=im.transpose(Image.FLIP_LEFT_RIGHT)
    im=im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*s),int((y1-y0)*s)),Image.NEAREST if s>=2 else Image.LANCZOS)
    d=ImageDraw.Draw(im)
    for x in range((x0//g+1)*g,x1,g):
        X=(x-x0)*s; d.line([(X,0),(X,6)],fill=(255,0,255),width=1); d.text((X+1,6),str(x),fill=(255,0,255))
    for y in range((y0//g+1)*g,y1,g):
        Y=(y-y0)*s; d.line([(0,Y),(6,Y)],fill=(255,0,255),width=1); d.text((7,Y-5),str(y),fill=(255,0,255))
    d.text((im.width-40,im.height-12),p[:6],fill=(0,0,255))
    tiles.append(im)
Wt=sum(t.width for t in tiles)+6*(len(tiles)-1); Ht=max(t.height for t in tiles)
o=Image.new("RGB",(Wt,Ht),(255,255,255)); x=0
for t in tiles: o.paste(t,(x,0)); x+=t.width+6
o.save(H+"/r1/look/"+name+".png"); print(H+"/r1/look/"+name+".png", o.size)
