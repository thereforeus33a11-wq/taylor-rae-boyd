import sys, os
from PIL import Image, ImageDraw
out=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2].split(',')); sc=float(sys.argv[3]); ims=sys.argv[4:]
res=Image.LANCZOS if sc<2.5 else Image.NEAREST
tiles=[]
for p in ims:
    lab,path=p.split(':',1)
    im=Image.open(path).convert('RGB').crop((x0,y0,x1,y1)).resize((int((x1-x0)*sc),int((y1-y0)*sc)),res)
    tiles.append((lab,im))
W=tiles[0][1].width; H=sum(t[1].height+16 for t in tiles)
P=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(P); y=0
for lab,im in tiles:
    d.text((3,y+2),lab,fill='black'); P.paste(im,(0,y+16)); y+=im.height+16
P.save(out)
