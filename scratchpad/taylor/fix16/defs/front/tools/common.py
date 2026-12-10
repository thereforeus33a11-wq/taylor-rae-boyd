from PIL import Image, ImageDraw, ImageFont
import numpy as np
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
D=S+'drive_pkg/upload/02/'
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
OUT=S+'taylor/fix16/defs/front/census/'
V={
 'v07':D+'v07/front_v7.png','v08':D+'v08/front_v8.png','v10':D+'v10/front_v10.png','v11':D+'v11/front_v11.png',
 'v12c':D+'v12/front_v12.png','v12b':D+'v12/bare_front_bare.png',
 'v13c':D+'v13/front_clothed_v13.png','v13b':D+'v13/front_bare_v13.png',
 'v14ac':D+'v14a/front_clothed_v14a.png','v14ab':D+'v14a/front_bare_v14a.png',
 'v14c':S+'taylor/fix14/front/clothed_v14.png','v14b':S+'taylor/fix14/front/bare_v14.png',
}
OG={'p1':U+'33a7fbe2-image.jpg','p2':U+'f0e82b9e-image.png','p3':U+'9a2d88df-image.jpg','af7a':U+'af7a4a11-image.png','b05':U+'05b4bed0-image.png'}
_cache={}
def load(k):
    if k not in _cache:
        p=V.get(k) or OG.get(k)
        _cache[k]=Image.open(p).convert('RGB')
    return _cache[k]
try:
    FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
except Exception:
    FONT=ImageFont.load_default()
def crop(k,box,h,ticks=False,step=50):
    im=load(k).crop(box); w0,h0=im.size; s=h/h0
    im=im.resize((max(1,int(round(w0*s))),h),Image.LANCZOS)
    d=ImageDraw.Draw(im)
    if ticks:
        x0,y0,x1,y1=box
        for x in range((x0//step+1)*step,x1,step):
            X=(x-x0)*s; d.line([(X,0),(X,8)],fill=(0,0,255)); d.text((X+2,0),str(x),fill=(0,0,255),font=FONT)
        for y in range((y0//step+1)*step,y1,step):
            Y=(y-y0)*s; d.line([(0,Y),(8,Y)],fill=(0,0,255)); d.text((2,Y+1),str(y),fill=(0,0,255),font=FONT)
    return im
def sheet(items,h,out,pad=6):
    ims=[]
    for lab,k,box,tk in items:
        im=crop(k,box,h,tk)
        c=Image.new('RGB',(im.width,h+20),(255,255,255)); c.paste(im,(0,20))
        ImageDraw.Draw(c).text((3,2),lab,fill=(200,0,0),font=FONT); ims.append(c)
    W=sum(i.width for i in ims)+pad*(len(ims)-1)
    sh=Image.new('RGB',(W,h+20),(255,255,255)); x=0
    for i in ims: sh.paste(i,(x,0)); x+=i.width+pad
    sh.save(OUT+out); return sh.size
def grid(rows,h,out,pad=6):
    shs=[]
    for r in rows:
        ims=[]
        for lab,k,box,tk in r:
            im=crop(k,box,h,tk)
            c=Image.new('RGB',(im.width,h+20),(255,255,255)); c.paste(im,(0,20))
            ImageDraw.Draw(c).text((3,2),lab,fill=(200,0,0),font=FONT); ims.append(c)
        W=sum(i.width for i in ims)+pad*(len(ims)-1)
        sh=Image.new('RGB',(W,h+20),(255,255,255)); x=0
        for i in ims: sh.paste(i,(x,0)); x+=i.width+pad
        shs.append(sh)
    W=max(s.width for s in shs); H=sum(s.height for s in shs)+pad*(len(shs)-1)
    g=Image.new('RGB',(W,H),(255,255,255)); y=0
    for s in shs: g.paste(s,(0,y)); y+=s.height+pad
    g.save(OUT+out); return g.size
