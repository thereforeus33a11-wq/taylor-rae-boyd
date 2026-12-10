import sys, numpy as np
from PIL import Image, ImageDraw
# usage: view.py out.jpg label:file4x ...  -> stacks eye strips (4x) from head4x crops
OX,OY,S=704,56,4
x0,x1,y0,y1=858,1066,300,370
rows=[]
for arg in sys.argv[2:]:
    lab,f=arg.split(':',1); im=Image.open(f).convert('RGB')
    c=im.crop(((x0-OX)*S,(y0-OY)*S,(x1-OX)*S,(y1-OY)*S))
    d=ImageDraw.Draw(c); d.text((6,4),lab,fill=(0,255,0)); rows.append(c)
W=rows[0].size[0]; Hh=sum(r.size[1] for r in rows); out=Image.new('RGB',(W,Hh))
y=0
for r in rows: out.paste(r,(0,y)); y+=r.size[1]
out.save(sys.argv[1],quality=92)
