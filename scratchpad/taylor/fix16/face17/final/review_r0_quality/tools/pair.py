#!/usr/bin/env python3
"""pair.py OUT scale W H label1:path1:x0:y0 label2:path2:x0:y0 ... -> side-by-side nearest crops of the same size at different offsets."""
import sys
from PIL import Image, ImageDraw, ImageFont
out=sys.argv[1]; s=int(sys.argv[2]); W=int(sys.argv[3]); H=int(sys.argv[4])
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
tiles=[]
for spec in sys.argv[5:]:
    lab,p,x0,y0=spec.split(':'); x0=int(x0); y0=int(y0)
    im=Image.open(p).convert('RGB').crop((x0,y0,x0+W,y0+H)).resize((W*s,H*s),Image.NEAREST)
    t=Image.new('RGB',(im.width,im.height+24),'white'); t.paste(im,(0,24))
    ImageDraw.Draw(t).text((4,3),f'{lab} x{x0}-{x0+W} y{y0}-{y0+H} @{s}x',fill='black',font=F); tiles.append(t)
o=Image.new('RGB',(sum(t.width for t in tiles)+8*(len(tiles)-1),tiles[0].height),'white'); x=0
for t in tiles: o.paste(t,(x,0)); x+=t.width+8
o.save(out); print(out,o.size)
