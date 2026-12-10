import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
R=T+'fix16/defs/herleft/review_r0_anatomy/'
IM={
 'v14b':T+'fix14/herleft/bare_v14.png','v14c':T+'fix14/herleft/clothed_v14.png',
 'v16b':T+'fix16/defs/herleft/bare_v16defs.png','v16c':T+'fix16/defs/herleft/clothed_v16defs.png',
 'v12b':S+'drive_pkg/upload/02/v12/bare_herleft_bare.png','v12c':S+'drive_pkg/upload/02/v12/herleft_v12.png',
 'v07':S+'drive_pkg/upload/02/v07/herleft_v7.png','v13b':S+'drive_pkg/upload/02/v13/herleft_bare_v13.png',
 'v13c':S+'drive_pkg/upload/02/v13/herleft_clothed_v13.png','hr14ab':S+'drive_pkg/upload/02/v14a/herright_bare_v14a.png',
 'af7a':U+'af7a4a11-image.png','05b4':U+'05b4bed0-image.png','p2':U+'f0e82b9e-image.png','p3':U+'9a2d88df-image.jpg','p1':U+'33a7fbe2-image.jpg',
}
_cache={}
def load(k):
    if k not in _cache:
        im=Image.open(IM[k]).convert('RGB')
        if k=='hr14ab': im=im.transpose(Image.FLIP_LEFT_RIGHT)
        _cache[k]=im
    return _cache[k]
try:
    F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
except Exception:
    F=ImageFont.load_default()
def crop(k,box,scale,resample=Image.NEAREST,enh=None):
    im=load(k).crop(box)
    w,h=im.size
    im=im.resize((int(w*scale),int(h*scale)),resample)
    if enh:
        im=ImageEnhance.Contrast(im).enhance(enh)
    return im
def grid_lines(im,box,scale,step=10,col=(0,255,255)):
    d=ImageDraw.Draw(im)
    x0,y0,x1,y1=box
    for x in range((x0//step+1)*step,x1,step):
        X=int((x-x0)*scale); 
        if x%50==0: d.line([(X,0),(X,6)],fill=col); d.text((X+1,6),str(x),fill=col,font=F)
    for y in range((y0//step+1)*step,y1,step):
        Y=int((y-y0)*scale)
        if y%50==0: d.line([(0,Y),(6,Y)],fill=col); d.text((8,Y-7),str(y),fill=col,font=F)
    return im
def sheet(panels,out,title='',cols=None,bg=(24,24,24)):
    # panels: list of (label, PIL image)
    cols=cols or len(panels)
    rows=(len(panels)+cols-1)//cols
    cw=[0]*cols; rh=[0]*rows
    for i,(l,im) in enumerate(panels):
        r,c=divmod(i,cols); cw[c]=max(cw[c],im.size[0]); rh[r]=max(rh[r],im.size[1]+20)
    W=sum(cw)+6*(cols+1); H=sum(rh)+6*(rows+1)+22
    s=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(s); d.text((6,4),title,fill=(255,255,255),font=F)
    y=26
    for r in range(rows):
        x=6
        for c in range(cols):
            i=r*cols+c
            if i<len(panels):
                l,im=panels[i]; d.text((x,y),l,fill=(255,230,90),font=F); s.paste(im,(x,y+20))
            x+=cw[c]+6
        y+=rh[r]+6
    s.save(out); print(out,s.size)
