import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
def pair(v, box, scale, out, enh=None):
    a=Image.open(f'{S}/venice_help/turnaround/final/clothed_{v}.png').convert('RGB').crop(box)
    b=Image.open(f'{S}/chest_flat/final/clothed_{v}.png').convert('RGB').crop(box)
    if enh:
        from PIL import ImageEnhance
        import numpy as np
        def boost(im):
            x=np.asarray(im).astype(float); x=np.clip((x/255.0)**enh*255,0,255).astype('uint8'); return Image.fromarray(x)
        a=boost(a); b=boost(b)
    w,h=a.size; W,H=int(w*scale),int(h*scale)
    a=a.resize((W,H),Image.LANCZOS); b=b.resize((W,H),Image.LANCZOS)
    c=Image.new('RGB',(2*W+10,H),'white'); c.paste(a,(0,0)); c.paste(b,(W+10,0)); c.save(out)
v=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))); sc=float(sys.argv[3]); out=sys.argv[4]; enh=float(sys.argv[5]) if len(sys.argv)>5 else None
pair(v,box,sc,out,enh)
