import sys, numpy as np
from PIL import Image, ImageDraw
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
B=SCR+'/fix16/outline/back/'
OUT=B+'review_r0_smooth/sheets/'
# usage: pair.py name kind scale x0 y0 x1 y1 [x0 y0 x1 y1 ...]
name=sys.argv[1]; kind=sys.argv[2]; S=int(sys.argv[3]); boxes=list(map(int,sys.argv[4:]))
v14=np.array(Image.open(SCR+f'/fix14/back/{kind}_v14.png').convert('RGB'))
v16=np.array(Image.open(B+f'{kind}_v16outline.png').convert('RGB'))
m=np.array(Image.open(B+f'{kind}_outline_change_mask.png').convert('L'))>0
rows=[]
for i in range(0,len(boxes),4):
    x0,y0,x1,y1=boxes[i:i+4]
    tiles=[]
    for a in (v14,v16):
        c=Image.fromarray(a[y0:y1,x0:x1]).resize(((x1-x0)*S,(y1-y0)*S),Image.NEAREST)
        d=ImageDraw.Draw(c)
        for xx in range(x0 - x0%10 + 10, x1, 10):
            L=12 if xx%50==0 else 6
            d.line([((xx-x0)*S,0),((xx-x0)*S,L)],fill=(255,0,255))
        for yy in range(y0 - y0%10 + 10, y1, 10):
            L=12 if yy%50==0 else 6
            d.line([(0,(yy-y0)*S),(L,(yy-y0)*S)],fill=(255,0,255))
        tiles.append(c)
    # change mask view: v16 with mask edges tinted
    mm=m[y0:y1,x0:x1]
    diff=(np.abs(v14[y0:y1,x0:x1].astype(int)-v16[y0:y1,x0:x1].astype(int)).max(2)>0)
    vis=v16[y0:y1,x0:x1].copy().astype(float)
    vis[mm]=vis[mm]*0.6+np.array([0,255,255])*0.4
    tiles.append(Image.fromarray(vis.astype('uint8')).resize(((x1-x0)*S,(y1-y0)*S),Image.NEAREST))
    W=sum(t.width for t in tiles)+20; H=tiles[0].height+18
    r=Image.new('RGB',(W,H),(30,30,30)); d=ImageDraw.Draw(r)
    px=0
    for t,lab in zip(tiles,['v14','v16','v16+mask']):
        r.paste(t,(px,18)); d.text((px+3,3),f'{lab} {kind} x{x0}-{x1} y{y0}-{y1} @{S}x',fill=(255,255,0)); px+=t.width+10
    rows.append(r)
W=max(r.width for r in rows); H=sum(r.height for r in rows)+5*len(rows)
sh=Image.new('RGB',(W,H),(30,30,30)); y=0
for r in rows: sh.paste(r,(0,y)); y+=r.height+5
sh.save(OUT+name+'.png'); print(OUT+name+'.png', sh.size)
