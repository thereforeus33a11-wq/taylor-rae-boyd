import json, numpy as np
from PIL import Image, ImageDraw
I='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/'
t=json.load(open('G1_D1_targets.json'))
SH=2440  # sheet sole row (full res)
def front_footfix(im):
    a=np.asarray(im)
    top=a[:2252]; foot=Image.fromarray(a[2252:2402]).resize((a.shape[1],120),Image.LANCZOS)
    out=np.full_like(a,201); out[:2252]=top; out[2252:2372]=np.asarray(foot)
    return Image.fromarray(out), 2371
views=[]
im=Image.open(I+'front/bare_v14clean.png').convert('RGB'); imf,s=front_footfix(im)
views.append(('FRONT v14, foot-fix simulated only (sheet, not an edit)',imf,s,(420,1280)))
views.append(('BACK v14 (no change shown)',Image.open(I+'back/bare_v14clean.png').convert('RGB'),2406,(420,1240)))
views.append(('HERLEFT v14 (no change shown)',Image.open(I+'herleft/bare_v14clean.png').convert('RGB'),2380,(420,1240)))
W=sum(x1-x0 for _,_,_,(x0,x1) in views)+420; H=SH+60
sheet=Image.new('RGB',(W,H),(235,235,235)); x=420
for name,im,sole,(x0,x1) in views:
    c=im.crop((x0,0,x1,im.height)); sheet.paste(c,(x,SH-sole)); 
    ImageDraw.Draw(sheet).text((x+10,10),name,fill=(0,0,0)); x+=x1-x0
d=ImageDraw.Draw(sheet)
col=[(200,0,0),(0,140,160),(200,120,0),(150,90,0),(150,0,150),(0,0,200),(0,120,0),(0,90,0),(150,0,200),(200,0,120),(0,100,220),(120,60,20),(0,0,0)]
i=0
for k,v in t['body'].items():
    y=SH-v['h']; c=col[i%len(col)]; i+=1
    for xx in range(420,W,14): d.line([(xx,y),(xx+8,y)],fill=c,width=3)
    d.text((6,y-12),'%s  h%d  %.2fHH'%(k[:34],v['h'],v['HH_below_crown']),fill=c)
for k,v in t['garment'].items():
    y=SH-v['h']
    for xx in range(420,W,24): d.line([(xx,y),(xx+5,y)],fill=(90,90,90),width=2)
sheet=sheet.resize((W//2,H//2),Image.LANCZOS); sheet.save('G1_D1_targets_sheet.png'); print(sheet.size)
