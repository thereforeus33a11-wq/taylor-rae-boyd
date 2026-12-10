import sys, os
import numpy as np
from PIL import Image, ImageDraw
# python cmp.py out box(x0,y0,x1,y1) scale img1 img2 ...  (labels = basenames)
out=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2].split(',')); sc=float(sys.argv[3]); ims=sys.argv[4:]
res=Image.LANCZOS if sc<2 else Image.NEAREST
tiles=[]
for p in ims:
    lab=p.split(':')[0] if ':' in p else os.path.basename(p)
    path=p.split(':')[-1]
    im=Image.open(path).convert('RGB').crop((x0,y0,x1,y1))
    im=im.resize((int((x1-x0)*sc),int((y1-y0)*sc)),res)
    tiles.append((lab,im))
W=sum(t[1].width for t in tiles)+8*(len(tiles)-1); H=tiles[0][1].height+18
P=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(P); x=0
for lab,im in tiles:
    P.paste(im,(x,18)); d.text((x+3,3),lab,fill='black'); x+=im.width+8
P.save(out)
