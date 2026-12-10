import json, sys
from PIL import Image, ImageDraw
sys.path.insert(0,'tools'); from draw import *
CF=json.load(open('work/computed_front.json'))['front']; CS=json.load(open('work/computed_side.json'))
c14=CF['v14_clothed']['colours']; c16=CF['v16_clothed']['colours']; hl=CS['herleft']['colours']; b14=CF['v14_bare']['colours']
rows=[
 ('pale strip under hem', [('A',(249,208,180)),('S',(246,214,185)),('B',(244,200,168)),('3qA',(243,222,202)),('3qB',(244,206,179))], [('v14',tuple(c14['pale_strip_nipple_col'])),('v16',tuple(c16['pale_strip_nipple_col'])),('side',tuple(hl['pale_strip'])),('PALE_R',(248,197,181))]),
 ('underboob mid tone (TAN)', [('nf typ',(228,158,131)),('3qA',(209,151,124)),('3qB',(228,161,136)),('3qB lt',(236,173,148))], [('v14',tuple(c14['underboob_mid'])),('v16',tuple(c16['underboob_mid'])),('side',tuple(hl['underboob_front']))]),
 ('lit area on the lune', [('A',(239,177,151)),('3qA',(231,176,150))], [('v14 and v16','no lit blob on the lune; flat tan then a core band')]),
 ('core shadow above crease', [('S',(207,139,114)),('A med',(195,122,91)),('B far',(187,106,78)),('3qA',(178,135,116))], [('v14',tuple(c14['core_band'])),('v16',tuple(c16['core_band'])),('side',tuple(hl['core_shadow']))]),
 ('crease / under-curve ink', [('nf',(55,14,4)),('3qA',(73,37,37)),('3qB',(42,7,6))], [('v14',(85,45,33)),('v14 dk',(47,9,0)),('v16',(18,11,9)),('bare',(18,11,9)),('side',tuple(hl['fold_ink']))]),
 ('rib skin below crease', [('3qA',(214,155,125)),('3qB',(228,167,144)),('S line',(242,184,163))], [('v14',tuple(c14['rib_below_crease'])),('v16',tuple(c16['rib_below_crease']))]),
 ('shirt lit / form shadow', [('lit',(234,233,235)),('cresc.',(161,165,179)),('far sh.',(151,184,210)),('3qA',(168,174,188))], [('lit',tuple(c14['shirt_lit'])),('wedge',tuple(c14['shirt_side_wedge'])),('over the bust','none (flat white)')]),
 ('hem red lit / shadow', [('lit',(203,47,52)),('shadow',(117,28,44))], [('lit',tuple(c14['hem_lit'])),('shadow',tuple(c14['hem_shadow_side']))]),
]
SW=74
im=Image.new('RGB',(1500,90+len(rows)*104),'white'); d=ImageDraw.Draw(im)
text(d,(14,8),'COLOURS: originals (left, from the near-front and 3q studies) vs ours (right, box medians, front her-right breast at the nipple column)',sz=18,bold=True)
text(d,(14,34),'nf = near-front study (58a6821a A, 6df88b20 B and strip S); 3qA = 9a2d88df panel; 3qB = 7570699c.  Ours: v14 = front clothed v14, v16 = rejected chest, side = herleft clothed v14',sz=13)
text(d,(300,60),'ORIGINALS',sz=15,bold=True,fill=(150,0,0)); text(d,(900,60),'OURS',sz=15,bold=True,fill=(0,60,150))
for j,(name,og,ours) in enumerate(rows):
    y=86+j*104
    text(d,(14,y+24),name,sz=14,bold=True)
    for i,(lab,col) in enumerate(og):
        x=300+i*(SW+36); d.rectangle([x,y,x+SW,y+50],fill=col,outline=(0,0,0))
        text(d,(x,y+54),lab,sz=12); text(d,(x,y+70),'%d,%d,%d'%col,sz=11)
    for i,(lab,col) in enumerate(ours):
        x=900+i*(SW+36)
        if isinstance(col,str): text(d,(x,y+16),lab+': '+col,sz=13,fill=(150,0,0)); continue
        d.rectangle([x,y,x+SW,y+50],fill=col,outline=(0,0,0)); text(d,(x,y+54),lab,sz=12); text(d,(x,y+70),'%d,%d,%d'%col,sz=11)
im.save('sheet5_colours_ours_vs_originals.png'); print(im.size)
