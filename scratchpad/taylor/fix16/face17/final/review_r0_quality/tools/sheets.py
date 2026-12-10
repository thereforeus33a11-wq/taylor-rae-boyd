#!/usr/bin/env python3
"""Annotated defect sheets for the v17face round-0 quality review."""
from PIL import Image, ImageDraw, ImageFont
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
P={'v17c':T+'fix16/face17/final/clothed_v17face.png','v17b':T+'fix16/face17/final/bare_v17face.png',
   'v14c':T+'fix14/front/clothed_v14.png','v14b':T+'fix14/front/bare_v14.png'}
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
Fs=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
# id, severity, box (x0,y0,x1,y1), short label
D=[('Q1','major',(716,222,748,248),'brow painted over hair'),
   ('Q2','major',(720,374,744,446),'soft kinked strokes L'),
   ('Q2','major',(858,352,886,444),'soft kinked strokes R'),
   ('Q3','minor',(652,244,684,300),'smeared strand shading'),
   ('Q4','minor',(758,383,768,393),'neck/jaw nub L'),
   ('Q4','minor',(832,383,842,393),'neck/jaw nub R'),
   ('Q5','minor',(843,436,877,448),'lavender halo strip'),
   ('Q6','minor',(942,373,954,392),'white smudge'),
   ('Q7','minor',(732,249,740,254),'lid dash L'),
   ('Q7','minor',(859,249,867,254),'lid dash R'),
   ('Q8','nit',(800,205,842,246),'soft lock texture'),
   ('Q9','nit',(715,242,724,252),'stray tick'),
   ('Q10','nit',(639,436,649,443),'orphan blue chip'),
   ('Q11','nit',(791,80,802,92),'grey ahoge root'),
   ('Q12','nit',(874,224,888,244),'brow tail fused to lock line')]
COL={'major':(230,0,0),'minor':(255,140,0),'nit':(0,120,255)}
def overview(key,out,x0=602,y0=60,x1=1022,y1=480,s=3):
    im=Image.open(P[key]).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
    d=ImageDraw.Draw(im)
    for i,sev,(a,b,c,e),lab in D:
        if key.endswith('b') and i=='Q8': b=175
        r=[(a-x0)*s-3,(b-y0)*s-3,(c-x0)*s+3,(e-y0)*s+3]
        d.rectangle(r,outline=COL[sev],width=3)
        d.text((r[0],r[1]-20),i,fill=COL[sev],font=F,stroke_width=2,stroke_fill='white')
    t=Image.new('RGB',(im.width,im.height+30),'white'); t.paste(im,(0,30))
    ImageDraw.Draw(t).text((6,5),f'{key}  x{x0}-{x1} y{y0}-{y1} @{s}x   red = major, orange = minor, blue = nit',fill='black',font=F)
    t.save(out); print(out,t.size)
overview('v17c','defects_clothed_3x.png')
overview('v17b','defects_bare_3x.png')
# insets: each defect at 6x/8x in v17c and v17b
ins=[('Q1 brow over hair (both)',(700,212,780,256),6,['v17c','v17b']),
     ('Q2 soft kinked strokes L (both)',(712,372,762,446),5,['v17c','v17b','v14c']),
     ('Q2 soft kinked strokes R (both)',(850,345,900,445),4,['v17c','v17b','v14c']),
     ('Q3 smeared strand shading L lock',(645,240,705,305),6,['v17c','v14c']),
     ('Q4 nubs L',(748,378,778,408),8,['v17c','v17b']),
     ('Q4 nubs R',(822,375,852,405),8,['v17c','v17b']),
     ('Q5 lavender halo',(830,420,900,452),6,['v17c','v14c']),
     ('Q6 white smudge',(925,360,975,405),8,['v17c','v17b']),
     ('Q7 lid dashes L',(726,244,760,262),10,['v17c']),
     ('Q7 lid dashes R',(845,244,879,262),10,['v17c']),
     ('Q8 soft lock texture',(788,190,848,248),6,['v17c','v17b']),
     ('Q10 orphan blue chip',(630,430,665,452),10,['v17c','v17b'])]
for n,(title,(x0,y0,x1,y1),s,keys) in enumerate(ins):
    tiles=[]
    for k in keys:
        im=Image.open(P[k]).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST)
        t=Image.new('RGB',(im.width,im.height+22),'white'); t.paste(im,(0,22))
        ImageDraw.Draw(t).text((4,3),f'{k} x{x0}-{x1} y{y0}-{y1} @{s}x',fill='black',font=Fs); tiles.append(t)
    W=sum(t.width for t in tiles)+8*(len(tiles)-1); H=tiles[0].height+28
    o=Image.new('RGB',(W,H),'white'); ImageDraw.Draw(o).text((4,4),title,fill=(200,0,0),font=F); x=0
    for t in tiles: o.paste(t,(x,28)); x+=t.width+8
    fn='inset_%02d_%s.png'%(n,title.split()[0]); o.save(fn); print(fn,o.size)
