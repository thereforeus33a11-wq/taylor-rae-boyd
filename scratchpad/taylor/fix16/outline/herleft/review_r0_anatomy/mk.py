import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/'
H='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/herleft/'
O=H+'review_r0_anatomy/'
imgs={}
def get(k,v):
    key=(k,v)
    if key not in imgs:
        p = B+k+'_v14.png' if v=='v14' else H+k+'_v16outline.png'
        imgs[key]=Image.open(p).convert('RGB')
    return imgs[key]
def crop(k,v,box,s):
    x0,y0,x1,y1=box
    im=get(k,v).crop(box)
    return im.resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
def diffimg(k,box,s):
    a=np.array(get(k,'v14').crop(box)).astype(int); b=np.array(get(k,'v16').crop(box)).astype(int)
    d=np.abs(a-b).max(2)
    g=(np.array(get(k,'v16').crop(box).convert('L')).astype(float)*0.5+100).astype(np.uint8)
    out=np.stack([g,g,g],2)
    m=d>0
    out[m]=[255,0,0]
    im=Image.fromarray(out)
    x0,y0,x1,y1=box
    return im.resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
def sheet(name, items, s=3, cols=None, diff=False):
    # items: list of (kind, box, label)
    tiles=[]
    for k,box,lab in items:
        row=[crop(k,'v14',box,s), crop(k,'v16',box,s)]
        if diff: row.append(diffimg(k,box,s))
        w=sum(t.width for t in row)+8*(len(row)-1); h=row[0].height+18
        t=Image.new('RGB',(w,h),(240,240,240)); d=ImageDraw.Draw(t)
        d.text((2,2),f'{k} {box} {lab}  [v14 | v16'+(' | diff]' if diff else ']'),fill=(180,0,0))
        x=0
        for r in row: t.paste(r,(x,18)); x+=r.width+8
        tiles.append(t)
    W=max(t.width for t in tiles); Hh=sum(t.height+6 for t in tiles)
    sh=Image.new('RGB',(W,Hh),(255,255,255)); y=0
    for t in tiles: sh.paste(t,(0,y)); y+=t.height+6
    sh.save(O+name); print(O+name, sh.size)
