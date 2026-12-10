import sys, json
from PIL import Image, ImageDraw
def sheet(panels, out, scale=2, title=None, resample=Image.LANCZOS):
    # panels: list of (path, box, label, scale_override)
    cs=[]
    for p in panels:
        path,box,label=p[:3]; s=p[3] if len(p)>3 else scale
        im=Image.open(path).convert('RGB').crop(box)
        im=im.resize((int(im.width*s),int(im.height*s)),resample)
        cs.append((im,label))
    H=max(c.height for c,_ in cs)+22+(16 if title else 0)
    W=sum(c.width for c,_ in cs)+8*(len(cs)+1)
    o=Image.new('RGB',(W,H),(25,25,25)); d=ImageDraw.Draw(o)
    y0=16 if title else 0
    if title: d.text((6,2),title,fill=(255,255,255))
    x=8
    for c,l in cs:
        d.text((x,y0+4),l,fill=(255,230,0)); o.paste(c,(x,y0+20)); x+=c.width+8
    o.save(out); print(out,o.size)
