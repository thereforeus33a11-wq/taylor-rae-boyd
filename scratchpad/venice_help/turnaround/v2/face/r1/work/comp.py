import sys, json, numpy as np
from PIL import Image, ImageFilter, ImageDraw
CANON='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png'
OX,OY=525,40
HEADBOX=(495,20,1195,720)
def build_mask(spec, size=640):
    m=Image.new('L',(size,size),0); d=ImageDraw.Draw(m)
    for sh in spec['shapes']:
        if sh[0]=='ell': d.ellipse(sh[1],fill=255)
        elif sh[0]=='poly': d.polygon([tuple(p) for p in sh[1]],fill=255)
        elif sh[0]=='sub_ell': d.ellipse(sh[1],fill=0)
        elif sh[0]=='sub_poly': d.polygon([tuple(p) for p in sh[1]],fill=0)
    return m.filter(ImageFilter.GaussianBlur(spec.get('feather',10)))
def composite(out_path, spec, dst_full, dst_head=None, warp=None):
    canon=Image.open(CANON).convert('RGB')
    o=Image.open(out_path).convert('RGB')
    if warp:  # warp = (scale_x, scale_y, dx, dy) applied about crop centre before cropping to 640
        sx,sy,dx,dy=warp
        o=o.resize((640,640),Image.LANCZOS)
        nw,nh=int(round(640*sx)),int(round(640*sy)); r=o.resize((nw,nh),Image.LANCZOS)
        base=Image.new('RGB',(640,640),(178,175,175)); base.paste(r,(int(320-nw/2+dx),int(320-nh/2+dy))); o=base
    else:
        o=o.resize((640,640),Image.LANCZOS)
    c=canon.crop((OX,OY,OX+640,OY+640))
    m=build_mask(spec)
    blended=Image.composite(o,c,m)
    full=canon.copy(); full.paste(blended,(OX,OY)); full.save(dst_full)
    if dst_head: full.crop(HEADBOX).save(dst_head)
    return full
if __name__=='__main__':
    out, specf, dst_full = sys.argv[1], sys.argv[2], sys.argv[3]
    dst_head = sys.argv[4] if len(sys.argv)>4 else None
    spec=json.load(open(specf)); composite(out, spec, dst_full, dst_head, spec.get('warp'))
