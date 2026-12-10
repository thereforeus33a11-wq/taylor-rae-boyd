import sys; sys.path.insert(0, __file__.rsplit('/',1)[0])
from draw import *
from data import A
OUT=sys.argv[1]
s=Sheet(A['file'],A['crop'],3)
tops,bots,_=hem_lines(A['file'],list(range(600,860,3)),500,565)
s.line(tops,(0,190,255),2); s.line(bots,(0,70,230),2)
s.line(A['under_near'],(230,0,190),3); s.line(A['under_far'],(230,0,190),3)
s.dashed(A['crescent'],(120,60,200),3); s.dashed(A['crescent_term'],(160,120,230),2)
N=A['near_N']; s.ell(N[:2],N[2:],(40,200,40),2); s.text((N[0],N[1]-14),'N',(0,120,0),15,'mb',bold=True)
for b in A['near_balls']: s.ell(b[:2],b[2:],(255,140,0),2)
s.text((A['near_balls'][0][0],A['near_balls'][0][1]-10),'b',(200,90,0),14,'mb',bold=True)
s.text((A['near_balls'][1][0],A['near_balls'][1][1]-10),'b',(200,90,0),14,'mb',bold=True)
f=A['far_bumps'][0]; s.ell(f[:2],f[2:4],(40,200,40),2); s.text((f[0],f[1]-10),'N far',(0,120,0),14,'mb',bold=True)
# dims at near nipple column
x=N[0]+0
s.vdim(x+40,505,515,(0,0,0),'10 nipple to hem top',size=13)
s.vdim(x+40,515,527,(0,70,230),'12 hem band',size=13)
s.vdim(x+8,527,582,(200,0,0),'55 exposed (0.164 HH)',side='r',size=13)
s.vdim(885,505,582,(110,0,110),'77 nipple to fold (0.230 HH)',side='r',size=13)
s.cross((775,582),(220,0,0)); s.text((775,588),'deepest (775,582)',(200,0,0),13,'ma')
s.dot((711,543),(220,0,0)); s.dot((843,538),(220,0,0)); s.dot((681,551),(220,0,0))
s.hdim(604,711,843,(110,0,110),'near breast chord 132 px (0.39 HH)')
s.hdim(560,681,711,(0,140,0),'gap 30',below=True,size=13)
s.hdim(612,583,681,(110,0,110),'far chord 98 (foreshortened)',size=13)
s.dot(A['crescent_top'],(120,60,200)); s.text(A['crescent_top'],'crescent tip y478 = top of the medial contour',(90,40,170),13,'rb',off=(-8,-2)); s.text(A['crescent_top'],'(low-confidence breast top)',(90,40,170),13,'rt',off=(-8,2))
s.text((800,452),'logo sits above the bumps',(120,0,0),13,'la')
lines=['Panel A  58a6821a (= bb4be775 = c59e6b45, md5 identical)',
 'Crop box x560-960, y430-620, shown at 3x.',
 'Pose: seated, leaning back on her left arm, right hand',
 'on head. Torso yawed ~10-20 deg to image-left (her right),',
 'seen from slightly below; chest roll 1-7 deg (her left up).',
 'Near breast = her LEFT (image right).',
 'HH = 335 px (crown-chin on the head axis; 335-350).',
 'NS (projected) = 170 px = 0.51 HH.',
 '#Key readings (raw px, this panel)',
 'Nipple bump (781,505) 25x20; balls 15x13 / 14x12 at -30/+27',
 'Bump bottom touches hem top ink (gap 0 px).',
 'Hem top ink 515, bottom 527 at nipple x.',
 'Under-curve: medial end (711,543) and lateral end',
 '(843,538) both meet the hem; deepest point 6 px',
 'medial of the nipple; ink fades out at the bottom.',
 'Exposed lower pole = 71 % of nipple-to-fold;',
 '55 % of the low-confidence breast height (478-582).',
 'Hem: flat across far breast, V-kink at x 680-685,',
 'arches over near breast (apex at nipple, +25 px).',
 'Lines: cyan/blue = hem top/bottom ink; magenta =',
 'under-curve ink trace; purple dashed = medial contour',
 'seen through the shirt (left edge of the grey crescent),',
 'light purple = its terminator; red dots = curve ends.',
 '#Caveats',
 'Reclined + low viewpoint enlarge the lower pole and',
 'shorten the upper slope. Gap is yaw-compressed.']
sw=[('pale strip under hem',(249,208,180)),('lower pole lit',(239,177,151)),('lower pole mid',(226,161,133)),
    ('cel shadow, medial lower pole',(195,122,91)),('cast shadow under far breast',(191,117,86)),('rib skin below fold',(227,163,136)),
    ('shirt lit',(234,233,235)),('shirt crescent shadow',(161,165,179)),('shirt far-side shadow',(151,184,210)),
    ('hem red lit',(203,47,52)),('hem red in shadow',(117,28,44))]
out=compose(s.img,'A  58a6821a sitting: crop top, underboob, K5 bumps (3x)',lines,swatches=sw)
out.save(OUT); print(out.size)
