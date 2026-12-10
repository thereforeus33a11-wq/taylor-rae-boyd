import sys
from PIL import Image, ImageDraw
# python zc.py out src X0 Y0 x0 y0 x1 y1 scale files...  (files are crops with origin X0,Y0 in src coords)
out, src = sys.argv[1], sys.argv[2]
X0,Y0,x0,y0,x1,y1 = map(int, sys.argv[3:9]); sc=float(sys.argv[9]); files=sys.argv[10:]
box=(x0,y0,x1,y1); bb=(x0-X0,y0-Y0,x1-X0,y1-Y0)
ims=[("SRC",Image.open(src).convert("RGB").crop(box))]+[(f.split('/')[-1][:44],Image.open(f).convert("RGB").crop(bb)) for f in files]
ims=[(n,i.resize((int(i.width*sc),int(i.height*sc)),Image.NEAREST if sc>=2 else Image.LANCZOS)) for n,i in ims]
cols=min(4,len(ims)); rows=(len(ims)+cols-1)//cols; w,h=ims[0][1].size
S=Image.new("RGB",(cols*(w+6),rows*(h+20)),"white"); d=ImageDraw.Draw(S)
for k,(n,i) in enumerate(ims):
    c,r=k%cols,k//cols; S.paste(i,(c*(w+6),r*(h+20)+20)); d.text((c*(w+6)+4,r*(h+20)+4),n,fill="black")
S.save(out)
