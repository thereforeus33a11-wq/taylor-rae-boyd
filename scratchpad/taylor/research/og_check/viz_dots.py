import sys; sys.path.insert(0,"/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/og_check")
import json, numpy as np
from PIL import Image, ImageDraw
from fk import load
f=sys.argv[1]; dj=sys.argv[2]; x0,y0,x1,y1=map(int,sys.argv[3:7]); s=float(sys.argv[7]); out=sys.argv[8]
im=Image.fromarray(load(f).astype(np.uint8)).crop((x0,y0,x1,y1))
im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
two=Image.new('RGB',(im.width*2+6,im.height),'white'); two.paste(im,(0,0)); 
ov=im.copy(); dr=ImageDraw.Draw(ov)
for d in json.load(open(dj)):
    x=(d['x']-x0)*s; y=(d['y']-y0)*s; r=max(2,d['diam']*s/2+1.5)
    if 0<=x<im.width and 0<=y<im.height: dr.ellipse([x-r,y-r,x+r,y+r],outline=(0,255,0))
two.paste(ov,(im.width+6,0)); two.save(out,quality=90)
