# side by side crops: python sbs.py out x0 y0 x1 y1 scale file1 [file2 ...]  ; file 'M:path' => mirrored
import sys
from PIL import Image, ImageOps, ImageDraw
out=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=float(sys.argv[6]); fs=sys.argv[7:]
ims=[]
for f in fs:
    m=f.startswith('M:'); p=f[2:] if m else f
    im=Image.open(p).convert('RGB')
    if m: im=ImageOps.mirror(im)
    c=im.crop((x0,y0,x1,y1)); c=c.resize((int((x1-x0)*sc),int((y1-y0)*sc)),Image.LANCZOS if sc<1 else Image.NEAREST)
    ims.append(c)
W=sum(i.width for i in ims)+6*(len(ims)-1); H=ims[0].height
o=Image.new('RGB',(W,H),(255,255,255)); x=0
for i in ims: o.paste(i,(x,0)); x+=i.width+6
o.save(out)
