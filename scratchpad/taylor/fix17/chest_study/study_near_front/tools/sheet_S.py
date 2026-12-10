import sys; sys.path.insert(0, __file__.rsplit('/',1)[0])
from draw import *
from data import S
OUT=sys.argv[1]
s=Sheet(S['file'],(590,0,965,130),3)
tops,bots,_=hem_lines(S['file'],list(range(600,890,2)),30,120)
s.line(tops,(0,190,255),2); s.line(bots,(0,70,230),2)
s.line(S['under_R'],(230,0,190),3); s.line(S['under_L'],(230,0,190),3)
N=S['near_N']; s.ell(N[:2],N[2:],(40,200,40),2); s.text((N[0],N[1]-14),'N',(0,120,0),15,'mb',bold=True)
for b in S['near_balls']: s.ell(b[:2],b[2:],(255,140,0),2)
b=S['left_ball']; s.ell(b[:2],b[2:],(255,140,0),2); s.text((b[0],b[1]-8),'b (inner ball, left)',(200,90,0),13,'mb',bold=True)
e=S['left_N_est']; s.ell(e,(27,24),(40,160,40),1); s.text((e[0]-12,e[1]+14),'N left: hidden by hair, est. x630',(0,110,0),12,'la')
s.vdim(895,39,56,(0,0,0),'17 nipple to hem top',size=13)
s.vdim(895,56,70,(0,70,230),'14 hem band',size=13)
s.vdim(853,70,102,(200,0,0),'32 exposed',side='l',size=13)
s.vdim(940,39,102,(110,0,110),'63 nipple to fold',side='l',size=12)
s.cross((844,102),(220,0,0)); s.text((844,106),'deepest (844,102)',(200,0,0),13,'ma')
s.cross((638,88.3),(220,0,0))
for p in [(770,71),(706,66)]: s.dot(p,(220,0,0))
s.hdim(80,706,770,(0,140,0),'sternum gap 64 px (0.30 NS)',below=True,size=13)
s.dot(S['hem_centre'],(0,150,0)); s.text(S['hem_centre'],'hem centre dip x742',(0,110,0),12,'ma',off=(0,30))
s.dot(S['sweat'],(0,120,200),3); s.text(S['sweat'],'sweat drop + trail',(0,90,160),12,'lm',off=(8,0))
s.text((872,98),'outer side runs on behind the hair',(120,0,90),12,'la',off=(4,10))
lines=['Panel S  6df88b20, top strip (the panel above the bike)',
 'Crop box x590-965, y0-130, shown at 3x.',
 'Most frontal view in this group: the hem dip at x742',
 'sits midway between the visible right nipple (849)',
 'and the estimated left nipple (630).',
 'Roll ~3 deg (image-right side 11 px lower at the hem',
 'and the inner balls). Camera slightly below chest.',
 'No head: HH estimated 380 px (350-400) from the hem',
 'band (14 px vs A 12 px) and bump sizes/spacing.',
 'NS = 216 +-6 px (left nipple x estimated).',
 '#Key readings (raw px)',
 'Right nipple bump (849,39) 27.5x24; balls 15.6x13.75',
 'and 15x15 at -31/+28; outer ball sits lower (50),',
 'following the breast curve. Bump bottoms 4-5 px',
 'above the hem top ink.',
 'Hem top ink 56, bottom 70 at nipple x. De-rotated, the',
 'hem is a straight bridge: ~54 at both nipples, 57 at',
 'the centre (dip 2.5-5 px), dropping lateral to them.',
 'Right under-curve: medial end (770,71) meets the hem,',
 'deepest point 5 px medial of the nipple, wide flat',
 'bottom 828-860, outer side runs on past x872.',
 'Left under-curve: deepest (638,88), medial end',
 '(706,66) rises to the hem. Gap 64 px between ends.',
 'Exposed = 51 % of nipple-to-fold (right), left 29 px.',
 '#Caveats',
 'HH and the left nipple are estimates; use the per-NS',
 'numbers for this panel. Hair hides the left breast.']
sw=[('pale strip under hem (at nipple, 12 px)',(246,214,185)),('lower pole tan',(228,162,137)),('core shadow over crease',(207,133,108)),
    ('reflected light line under crease',(241,184,162)),('rib below fold',(235,169,145)),('sternum gap skin',(231,167,142)),
    ('shirt lit',(235,236,237)),('hem red lit',(207,48,43)),('crease ink (darkest px)',(56,14,2))]
out=compose(s.img,'S  6df88b20 top strip: the most frontal chest view (3x)',lines,swatches=sw)
out.save(OUT); print(out.size)
