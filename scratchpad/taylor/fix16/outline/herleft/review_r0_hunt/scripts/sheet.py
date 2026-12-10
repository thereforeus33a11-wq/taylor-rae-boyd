import numpy as np
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=S+'/fix16/outline/herleft'
OUT=H+'/review_r0_hunt'
c={}
def load(k):
    if k not in c:
        c[k]=(np.array(Image.open(S+f'/fix14/herleft/{k}_v14.png').convert('RGB')),np.array(Image.open(H+f'/{k}_v16outline.png').convert('RGB')))
    return c[k]
items=[
 ('D1 tuft wisps cut by band','bare',662,1030,702,1130),
 ('D2 freckles erased near band','bare',985,1130,1025,1220),
 ('D3 nipple smeared/faded','bare',652,550,690,600),
 ('D4 shoulder band seam y505','bare',935,485,970,560),
 ('D5 arm-back band cut + smear','bare',925,780,965,890),
 ('D6 waist-gap apex','bare',850,766,878,796),
 ('D7 gluteal corner band','bare',950,1255,995,1350),
 ('D8 armpit beaded highlight','bare',820,540,850,600),
 ('D9 buttock band wedge','clothed',985,1150,1025,1230),
 ('D12 forearm brown fringe','bare',845,1095,875,1140),
 ('D13 crease pinch','bare',672,632,702,652),
 ('D26 torso line grey bump','bare',850,1035,872,1060),
]
Z=4; cellw=0
cells=[]
for lab,k,x0,y0,x1,y1 in items:
    a,b=load(k)
    z=min(Z, max(2, 240//max(x1-x0,1)))
    pa=Image.fromarray(a[y0:y1,x0:x1]).resize(((x1-x0)*z,(y1-y0)*z),Image.NEAREST)
    pb=Image.fromarray(b[y0:y1,x0:x1]).resize(((x1-x0)*z,(y1-y0)*z),Image.NEAREST)
    w=pa.width*2+6; h=pa.height+28
    im=Image.new('RGB',(w,h),'white'); im.paste(pa,(0,28)); im.paste(pb,(pa.width+6,28))
    d=ImageDraw.Draw(im); d.text((2,2),lab,fill='black'); d.text((2,14),f'{k} x{x0}-{x1} y{y0}-{y1} {z}x  v14 | v16',fill='black')
    cells.append(im)
cols=4
rows=(len(cells)+cols-1)//cols
W=max(cc.width for cc in cells); Hh=max(cc.height for cc in cells)
sheet=Image.new('RGB',(cols*(W+10),rows*(Hh+10)),'white')
for i,cc in enumerate(cells):
    sheet.paste(cc,((i%cols)*(W+10),(i//cols)*(Hh+10)))
sheet.save(OUT+'/defects_sheet_herleft.png'); print(OUT+'/defects_sheet_herleft.png', sheet.size)
