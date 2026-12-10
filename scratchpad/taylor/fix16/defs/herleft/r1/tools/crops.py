"""crops.py NAME x0 y0 x1 y1 scale img1 [img2 ...] -> r1/look/NAME.png (side by side, labels, grid ticks).
img spec: path or path@mirror (mirrors a herright image into herleft coords)."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw
OUT='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/herleft/r1/look'
name=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=float(sys.argv[6]); specs=sys.argv[7:]
tiles=[]
for sp in specs:
    mir=sp.endswith('@mirror'); p=sp.replace('@mirror','')
    im=Image.open(p).convert('RGB')
    if mir: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    c=im.crop((x0,y0,x1,y1)); W,H=int((x1-x0)*sc),int((y1-y0)*sc)
    c=c.resize((W,H),Image.NEAREST if sc>=3 else Image.LANCZOS)
    t=Image.new('RGB',(W,H+16),(20,20,20)); t.paste(c,(0,16)); d=ImageDraw.Draw(t)
    lab=os.path.basename(os.path.dirname(p))+'/'+os.path.basename(p)+(' MIR' if mir else '')
    d.text((2,2),lab[-60:],fill=(255,255,0))
    step=10 if (x1-x0)<=120 else (25 if (x1-x0)<=300 else 50)
    for gx in range((x0//step+1)*step,x1,step):
        X=int((gx-x0)*sc); d.line([(X,16),(X,22)],fill=(0,255,255)); 
        if (gx//step)%2==0: d.text((X+1,18),str(gx),fill=(0,255,255))
    for gy in range((y0//step+1)*step,y1,step):
        Y=int((gy-y0)*sc)+16; d.line([(0,Y),(6,Y)],fill=(0,255,255)); 
        if (gy//step)%2==0: d.text((7,Y-5),str(gy),fill=(0,255,255))
    tiles.append(t)
W=sum(t.width for t in tiles)+4*(len(tiles)-1); H=max(t.height for t in tiles)
S=Image.new('RGB',(W,H),(60,60,60)); x=0
for t in tiles: S.paste(t,(x,0)); x+=t.width+4
S.save(os.path.join(OUT,name+'.png')); print(os.path.join(OUT,name+'.png'), S.size)
