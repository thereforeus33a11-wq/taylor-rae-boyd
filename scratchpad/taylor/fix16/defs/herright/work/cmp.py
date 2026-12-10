import sys
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'
kind=sys.argv[1]; s=float(sys.argv[2]); box=tuple(map(int,sys.argv[3:7])); out=sys.argv[7]
comp=sys.argv[8] if len(sys.argv)>8 else f'{H}/out/{kind}_defs_composite.png'
a=Image.open(f'{T}/fix14/herright/{kind}_v14.png').convert('RGB').crop(box)
b=Image.open(comp).convert('RGB').crop(box)
w,h=a.size; W,Hh=int(w*s),int(h*s)
rs=Image.NEAREST if s>=3 else Image.LANCZOS
a=a.resize((W,Hh),rs); b=b.resize((W,Hh),rs)
o=Image.new('RGB',(2*W+6,Hh+14),'white'); o.paste(a,(0,14)); o.paste(b,(W+6,14))
d=ImageDraw.Draw(o); d.text((2,1),f'v14 {kind} {box}',fill=(0,0,0)); d.text((W+8,1),'v16defs',fill=(0,0,0))
o.save(out)
