import sys; sys.path.insert(0, __file__.rsplit('/',1)[0])
from draw import *
from data import B
OUT=sys.argv[1]
s=Sheet(B['file'],(470,455,760,580),4)
tops,bots,_=hem_lines(B['file'],list(range(500,712,2)),495,560)
s.line(tops,(0,190,255),2); s.line(bots,(0,70,230),2)
s.line(B['under_near'],(230,0,190),3); s.line(B['under_far'],(230,0,190),3)
s.dashed(B['crescent'],(120,60,200),3); s.dashed(B['crescent_term'],(160,120,230),2)
N=B['near_N']; s.ell(N[:2],N[2:],(40,200,40),2); s.text((N[0],N[1]-11),'N',(0,120,0),15,'mb',bold=True)
for b in B['near_balls']: s.ell(b[:2],b[2:],(255,140,0),2)
s.text((B['near_balls'][0][0]-4,B['near_balls'][0][1]-7),'b',(200,90,0),14,'rb',bold=True)
s.text((B['near_balls'][1][0]+5,B['near_balls'][1][1]-7),'b',(200,90,0),14,'lb',bold=True)
f=B['far_bumps'][0]; s.ell(f[:2],f[2:4],(40,200,40),2); s.text((f[0]+2,f[1]-8),'N? far',(0,120,0),13,'lb',bold=True)
g=B['far_bumps'][1]; s.ell(g[:2],g[2:4],(255,140,0),2); s.text((g[0]-6,g[1]+10),'? (partial)',(200,90,0),12,'rt',bold=True)
s.vdim(690,498.5,514,(0,0,0),'15.5 nipple to hem top',size=13)
s.vdim(690,514,523.5,(0,70,230),'10 hem band',size=13)
s.vdim(652,523.5,550,(200,0,0),'27 exposed',side='r',size=13)
s.vdim(745,498.5,550,(110,0,110),'51.5 nipple to fold',side='l',size=13)
s.cross((644,550),(220,0,0)); s.text((644,553),'deepest (644,550)',(200,0,0),13,'ma')
s.cross((512,565),(220,0,0)); s.text((512,568),'far deepest (512,565)',(200,0,0),13,'ma')
for p in [(609,541),(566,543),(504,548)]: s.dot(p,(220,0,0))
s.dot((675,543),(230,120,120)); s.text((676,540),'ink fades (lost line)',(150,0,0),12,'lb')
s.hdim(538,566,609,(0,140,0),'gap 43',below=False,size=13)
s.hdim(574,504,566,(110,0,110),'far chord 62',size=13)
s.dot(B['crescent_top'],(120,60,200)); s.text(B['crescent_top'],'crescent tip y483',(90,40,170),13,'rb',off=(-6,-2))
s.text((560,468),'tension streak from the V',(90,90,130),12,'la')
lines=['Panel B  6df88b20 (main bike panel)',
 'Crop box x470-760, y455-580, shown at 4x.',
 'Pose: riding upright; torso centre line vertical',
 '(neck V (581,476) to navel (584,755), 0.6 deg).',
 'Yaw ~10-20 deg to image-left; slightly low camera.',
 'Her left arm reaches forward to the grip: the near',
 '(her left, image-right) breast and shoulder ride up',
 '(shoulders 7.6 deg, eye line 5.5 deg, hem 3-9 deg).',
 'HH = 275 px (crown 76 clipped by the panel edge,',
 'chin 347; check: nipple-navel 245 = 0.89 HH).',
 'NS (projected) = 138 px = 0.50 HH.',
 '#Key readings (raw px)',
 'Nipple bump (650.5,498.5) 19x17; balls 12x8.5 / 9x10',
 'at -20.5/+15. Bump bottom 7 px above the hem top.',
 'Hem top ink 514, bottom 523.5 at nipple x.',
 'Near under-curve: medial end (609,541) meets the',
 'hem; flat-ish bottom 626-662 at y 549-550; the lateral',
 'end fades out at x 675 (no closure on that side).',
 'Far under-curve: steep lateral side at the silhouette,',
 'deepest (512,565) under the far bump, medial end',
 '(566,543) meets the hem. Sternum gap 43 px.',
 'Exposed = 51 % of nipple-to-fold; 39 % of the',
 'low-confidence height (483-550).',
 '#Caveats',
 'Small scale (HH 275): +-1 px = +-0.4 % HH.',
 'The far breast shows only 2 bumps; which is the',
 'nipple is ambiguous. Lateral side of near breast',
 'is hidden by the raised arm/hand below y 548.']
sw=[('pale strip under hem',(244,200,168)),('lower pole tan',(227,153,126)),('lower pole medial shade',(203,128,100)),
    ('far: core shadow over crease',(187,106,78)),('cast shadow on ribs, far',(186,112,85)),('rib/sternum skin',(223,154,125)),
    ('shirt lit',(226,225,229)),('shirt crescent shadow',(162,167,182)),('hem red lit',(199,53,46)),('hem red in shadow',(119,26,48))]
out=compose(s.img,'B  6df88b20 on the bike: crop top, underboob, K5 bumps (4x)',lines,swatches=sw)
out.save(OUT); print(out.size)
