import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/head_sweep/'
m=json.load(open(D+'measure.json'))
items=[('now','source','now'),('h08','h08','+8%'),('h16','h16','+16%'),('h21','h21','+21%'),
       ('h32','h32','+32%'),('h44','h44','+44%'),('hog','hog','+53%')]
def heads(k): return m[k]['heads'] if k=='source' else m[k]['heads_tall']
def label(f,k,p):
    h=round(heads(k),1)
    if f=='now': return ['now (%.1f heads)'%h]
    if f=='h21': return ['+21%% (%.1f,'%h,'before the 8-heads change)']
    if f=='hog': return ['+53% (5.6, OG)']  # OG target 5.56; measured 5.54 with the same ~-0.03 offset as 'now' (7.96 vs 7.997)
    return ['%s (%.1f)'%(p,h)]
BG=(12,12,12); HEM=1285; BOT=3059
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26)
LC=(215,215,215)
def build(kind,out,target_w=2800):
    crops=[];ks=[]
    for f,k,p in items:
        im=Image.open(D+f+'.png').convert('RGB'); bb=m[k]['outline_bbox']
        top=bb['top']; H=BOT-top+1
        if kind=='full':
            box=(bb['left']-8,top-8,bb['right']+9,BOT+9)
        else:
            a=np.asarray(im.convert('L'))[top:HEM]
            cols=np.where((a>40).any(0))[0]
            box=(cols[0]-8,top-8,cols[-1]+9,HEM)
        crops.append(im.crop(box)); ks.append(1.0/H)   # equal outline height
    # uniform zoom so total width ~target
    gap=24
    raw=sum(c.width*k for c,k in zip(crops,ks))
    z=(target_w-gap*8)/raw
    sc=[c.resize((max(1,round(c.width*k*z)),max(1,round(c.height*k*z))),Image.LANCZOS) for c,k in zip(crops,ks)]
    # align: outline top aligned (all same outline height), so align by top
    hmax=max(s.height for s in sc); lab_h=80
    W=sum(s.width for s in sc)+gap*8; Hs=hmax+lab_h+40
    sheet=Image.new('RGB',(W,Hs),BG); d=ImageDraw.Draw(sheet); x=gap
    for s,(f,k,p) in zip(sc,items):
        sheet.paste(s,(x,24)); cx=x+s.width//2; y=24+hmax+12
        for ln in label(f,k,p):
            tw=d.textlength(ln,font=font); d.text((cx-tw/2,y),ln,fill=LC,font=font); y+=32
        x+=s.width+gap
    sheet.save(D+out,quality=92)
    print(out,sheet.size,'zoom',[round(k*z,4) for k in ks])
build('full','lineup_full.jpg')
build('heads','lineup_heads.jpg')
