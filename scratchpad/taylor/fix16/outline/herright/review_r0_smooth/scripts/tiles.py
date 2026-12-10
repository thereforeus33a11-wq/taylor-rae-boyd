import numpy as np, sys, os
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=SCR+'/fix16/outline/herright'
OUT=R+'/review_r0_smooth/crops'
T=80; S=4
def lab(img,txt):
    d=ImageDraw.Draw(img); d.rectangle([0,0,len(txt)*6+4,11],fill=(255,255,255)); d.text((2,0),txt,fill=(0,0,0))
for k in ['bare','clothed']:
    b=Image.open(f'{SCR}/fix14/herright/{k}_v14.png').convert('RGB')
    r=Image.open(f'{R}/{k}_v16outline.png').convert('RGB')
    cm=np.array(Image.open(f'{R}/{k}_outline_change_mask.png').convert('L'))>0
    sm=np.array(Image.open(f'{R}/{k}_silhouette_mask.png').convert('L'))>0
    edge=sm ^ ndi.binary_erosion(sm)
    items=[]
    for y in range(440,2440,T):
        for x in range(520,1080,T):
            c=cm[y:y+T,x:x+T].sum(); e=edge[y:y+T,x:x+T].sum()
            if c>0 or (e>0 and y>452): items.append((x,y,c))
    # pairs for changed, singles for unchanged
    cells=[]
    for x,y,c in items:
        box=(x,y,x+T,y+T)
        rv=r.crop(box).resize((T*S,T*S),Image.NEAREST)
        if c>0:
            bv=b.crop(box).resize((T*S,T*S),Image.NEAREST)
            cell=Image.new('RGB',(2*T*S+6,T*S),(255,0,255)); cell.paste(bv,(0,0)); cell.paste(rv,(T*S+6,0))
            lab(cell,f'{k} v14|v16 x{x} y{y}')
        else:
            cell=Image.new('RGB',(T*S,T*S)); cell.paste(rv,(0,0)); lab(cell,f'{k} v16=v14 x{x} y{y}')
        cells.append(cell)
    # pack rows max width 1950
    rows=[];cur=[];w=0
    for c in cells:
        if w+c.width>1950: rows.append(cur);cur=[];w=0
        cur.append(c); w+=c.width+4
    if cur: rows.append(cur)
    n=0
    for i in range(0,len(rows),3):
        rr=rows[i:i+3]
        W=max(sum(c.width+4 for c in row) for row in rr); H=sum(T*S+4 for _ in rr)
        sh=Image.new('RGB',(W,H),(40,40,40)); yy=0
        for row in rr:
            xx=0
            for c in row: sh.paste(c,(xx,yy)); xx+=c.width+4
            yy+=T*S+4
        sh.save(f'{OUT}/{k}_tiles4x_{n:02d}.png'); n+=1
    print(k,n,'sheets')
