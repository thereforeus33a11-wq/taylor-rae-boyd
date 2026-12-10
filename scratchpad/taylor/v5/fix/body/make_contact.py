import numpy as np
from PIL import Image, ImageDraw
from lib import *
q = load(BASE); s = load('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/fix/out_body.png')
items = [
 ('1 sleeve band (her right, image-left)', (636,566,700,640), 4),
 ('2 navel piercing: ball, tan cavity, bezel + oval gem', (758,806,804,876), 4),
 ('3 crotch strips filled + inner-thigh rims (both legs)', (692,1150,872,1360), 2),
 ('4a outer hip image-right: wedge, seam ramp, rim', (996,1096,1060,1222), 3),
 ('4b outer hip image-left: rim ramp', (548,1136,592,1222), 3),
 ('5 logo: E bar, DELIVERY sheared parallel, moved (-40,+12)', (796,506,1000,612), 2),
 ('6 fly button: rim, dark ring, grey dome, crescent', (754,1034,800,1076), 5),
 ('7a pocket image-left: J cut to a short notch', (564,1028,662,1094), 3),
 ('7b pocket image-right: J cut to a short notch', (892,1028,1024,1094), 3),
 ('8 tuft polish: tapered tips, two S-kinks (no erase)', (714,976,842,1040), 3),
]
pad = 10; font_h = 16
rows = []
for label,(x0,y0,x1,y1),sc in items:
    A = Image.fromarray(q[y0:y1,x0:x1]).resize(((x1-x0)*sc,(y1-y0)*sc), Image.NEAREST)
    B = Image.fromarray(s[y0:y1,x0:x1]).resize(((x1-x0)*sc,(y1-y0)*sc), Image.NEAREST)
    w = A.width*2 + pad; h = A.height + font_h + 4
    im = Image.new('RGB',(w,h),(250,250,250)); d = ImageDraw.Draw(im)
    d.text((2,2), f'{label}   [{x0}-{x1} x {y0}-{y1}, {sc}x]   before | after', fill=(0,0,0))
    im.paste(A,(0,font_h+4)); im.paste(B,(A.width+pad,font_h+4))
    rows.append(im)
# 1x overview
X0,Y0,X1,Y1 = 520,480,1120,1400
A = Image.fromarray(q[Y0:Y1,X0:X1]); B = Image.fromarray(s[Y0:Y1,X0:X1])
im = Image.new('RGB',(A.width*2+pad, A.height+font_h+4),(250,250,250)); d=ImageDraw.Draw(im)
d.text((2,2), f'overview at 1x [{X0}-{X1} x {Y0}-{Y1}]   before | after', fill=(0,0,0))
im.paste(A,(0,font_h+4)); im.paste(B,(A.width+pad,font_h+4)); rows.append(im)
# pack items into two columns, overview as a full-width bottom row
ov = rows.pop()
colw = max(r.width for r in rows)
left, right, hl, hr = [], [], 0, 0
for r in sorted(rows, key=lambda r: -r.height):
    if hl <= hr: left.append(r); hl += r.height + pad
    else: right.append(r); hr += r.height + pad
W = max(colw*2 + 3*pad, ov.width + 2*pad); Hh = max(hl,hr) + pad + ov.height + pad
sheet = Image.new('RGB',(W,Hh),(225,225,225))
sheet.paste(ov,(pad, max(hl,hr) + pad))
for col,lst in ((0,left),(1,right)):
    y = pad
    for r in lst:
        sheet.paste(r,(pad + col*(colw+pad), y)); y += r.height + pad
sheet.save('contact_body.png')
print(sheet.size)
