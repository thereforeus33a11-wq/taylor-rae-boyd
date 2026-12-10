# sheet.py out stage items.json : contact sheet of review boxes, v13 vs stage, both images per item
import sys, json, re
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from PIL import Image, ImageDraw
from common14 import *
out,stage=sys.argv[1],sys.argv[2]; items=json.load(open(sys.argv[3]))
imgs={'c13':Image.open(P['c13']).convert('RGB'),'b13':Image.open(P['b13']).convert('RGB'),
      'C':Image.open(f'{ST}/C_{stage}.png').convert('RGB'),'B':Image.open(f'{ST}/B_{stage}.png').convert('RGB')}
rows=[]
for it in items:
    x0,y0,x1,y1=it['box']; pad=it.get('pad',12); sc=it.get('sc',3)
    x0-=pad;y0-=pad;x1+=pad;y1+=pad
    tiles=[]
    for k in it.get('show',['c13','C','b13','B']):
        im=imgs[k].crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST); tiles.append((k,im))
    w=sum(t.width+4 for _,t in tiles); h=max(t.height for _,t in tiles)+16
    R=Image.new('RGB',(w,h),'white'); d=ImageDraw.Draw(R); x=0
    for k,t in tiles: R.paste(t,(x,16)); d.text((x+2,2),f"{it['id']} {k} {x0},{y0}",fill='red'); x+=t.width+4
    rows.append(R)
W_=max(r.width for r in rows); H_=sum(r.height+4 for r in rows)
S_=Image.new('RGB',(W_,H_),'white'); y=0
for r in rows: S_.paste(r,(0,y)); y+=r.height+4
S_.save(out); print(S_.size)
