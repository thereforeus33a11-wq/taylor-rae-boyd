import numpy as np
from PIL import Image, ImageDraw, ImageFont
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
U=S+'drive_pkg/upload/02/'
OGD='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
OUT=S+'taylor/fix16/defs/herleft/census/'
V={
 'v07':U+'v07/herleft_v7.png','v08':U+'v08/herleft_v8.png','v10':U+'v10/herleft_v10.png','v11':U+'v11/herleft_v11.png',
 'v12c':U+'v12/herleft_v12.png','v12b':U+'v12/bare_herleft_bare.png',
 'v13c':U+'v13/herleft_clothed_v13.png','v13b':U+'v13/herleft_bare_v13.png',
 'v14c':S+'taylor/fix14/herleft/clothed_v14.png','v14b':S+'taylor/fix14/herleft/bare_v14.png',
 # herright mirrored (for extra evidence)
 'hr12b':U+'v12/bare_herright_bare.png','hr14ab':U+'v14a/herright_bare_v14a.png','hr13b':U+'v13/herright_bare_v13.png',
}
MIRROR={'hr12b','hr14ab','hr13b'}
_c={}
def load(k):
    if k in _c: return _c[k]
    im=Image.open(V[k]).convert('RGB')
    if k in MIRROR: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    a=np.asarray(im); _c[k]=a; return a
try:
    FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
except Exception:
    FONT=ImageFont.load_default()
def label(im,t):
    im=im.copy(); d=ImageDraw.Draw(im)
    d.rectangle([0,0,min(im.width,9*len(t)+8),20],fill=(255,255,255)); d.text((3,1),t,fill=(200,0,0),font=FONT); return im
def crop(k,box,s):
    a=load(k)[box[1]:box[3],box[0]:box[2]]
    im=Image.fromarray(a); return im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
def ogcrop(f,box,h,flip=False):
    im=Image.open(OGD+f).convert('RGB').crop(box)
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    s=h/im.height; return im.resize((int(im.width*s),h),Image.LANCZOS)
def sheet(tiles,name,maxw=3000):
    rows=[];cur=[];w=0
    for n,t in tiles:
        if cur and w+t.width>maxw: rows.append(cur);cur=[];w=0
        cur.append((n,t)); w+=t.width+6
    if cur: rows.append(cur)
    W=max(sum(t.width+6 for _,t in r) for r in rows); H=sum(max(t.height for _,t in r)+6 for r in rows)
    sh=Image.new('RGB',(W,H),(255,255,255)); y=0
    for r in rows:
        x=0
        for n,t in r: sh.paste(label(t,n),(x,y)); x+=t.width+6
        y+=max(t.height for _,t in r)+6
    sh.save(OUT+name); return sh.size
def enh(im,amt=2.0):
    # local contrast enhance to see faint lines
    import cv2
    a=np.asarray(im).astype(np.float32)
    bl=cv2.GaussianBlur(a,(0,0),6)
    o=np.clip(bl+(a-bl)*amt,0,255).astype(np.uint8); return Image.fromarray(o)
