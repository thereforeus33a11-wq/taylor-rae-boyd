import sys
from PIL import Image, ImageDraw
# cmp.py out x0 y0 x1 y1 scale file1 file2 ...
out=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=float(sys.argv[6]); fs=sys.argv[7:]
ims=[]
for f in fs:
    im=Image.open(f).convert('RGB').crop((x0,y0,x1,y1)); ims.append(im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS))
W=sum(i.width for i in ims)+10*(len(ims)-1); H=ims[0].height+14
c=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(c); x=0
for f,i in zip(fs,ims):
    c.paste(i,(x,14)); d.text((x+2,1),f.split('/')[-1]+f' ({x0},{y0})',fill='black'); x+=i.width+10
c.save(out)
