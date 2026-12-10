import numpy as np, json
from PIL import Image, ImageDraw
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=SCR+'/fix16/outline/herright'
D=[ # id, kinds, box, new(1)/left(0)
('N1','bc',(712,878,728,932),1),('N2','b',(702,496,718,538),1),('N3','bc',(704,774,726,816),1),('N4','bc',(714,864,726,884),1),
('N5','b',(793,1040,805,1056),1),('N6','b',(984,826,999,852),1),('N7','bc',(724,962,740,1005),1),('N8','bc',(652,1094,680,1256),1),
('N9','bc',(688,1284,724,1314),1),('N10','bc',(726,1680,748,1702),1),('N11','bc',(808,2056,828,2126),1),('N12','b',(928,2310,994,2319),1),
('N13','c',(934,2310,984,2318),1),('N14','b',(938,2338,1002,2380),1),('N15','c',(696,2292,712,2332),1),('N16','b',(695,2330,700,2338),1),
('N17','b',(832,492,848,548),1),('N18','bc',(780,776,792,816),1),('N19','c',(704,972,732,1014),1),('N20','bc',(950,1246,968,1384),1),
('N21','b',(980,1026,992,1050),1),
('L1','bc',(545,452,722,900),0),('L2','c',(976,540,1016,652),0),('L3','c',(636,1002,714,1194),0),('L4','c',(938,1078,1002,1230),0),
('L5','bc',(986,840,1008,942),0),('L6','bc',(796,846,826,896),0),('L7','bc',(814,2044,830,2064),0),('L8','c',(790,1090,810,1115),0),
('L9','c',(680,2266,1030,2396),0)]
for k,kk in [('bare','b'),('clothed','c')]:
    im=Image.open(f'{R}/{k}_v16outline.png').convert('RGB').crop((520,440,1060,2420))
    S=2; im=im.resize((im.width*S,im.height*S),Image.LANCZOS); d=ImageDraw.Draw(im)
    for i,kinds,(x0,y0,x1,y1),new in D:
        if kk not in kinds: continue
        col=(255,0,0) if new else (0,90,255)
        bx=[(x0-520)*S-3,(y0-440)*S-3,(x1-520)*S+3,(y1-440)*S+3]
        d.rectangle(bx,outline=col,width=3)
        tx=bx[2]+4 if bx[2]+60<im.width else bx[0]-50
        d.rectangle([tx,bx[1],tx+34,bx[1]+12],fill=(255,255,255)); d.text((tx+2,bx[1]),i,fill=col)
    d.rectangle([0,0,420,14],fill=(255,255,255)); d.text((2,1),f'herright {k} v16outline: red = NEW (repair), blue = LEFT from v14',fill=(0,0,0))
    # split into two halves vertically for readability
    h=im.height//2
    im.crop((0,0,im.width,h)).save(f'{R}/review_r0_smooth/defects_{k}_top.png')
    im.crop((0,h,im.width,im.height)).save(f'{R}/review_r0_smooth/defects_{k}_bottom.png')
print('ok')
