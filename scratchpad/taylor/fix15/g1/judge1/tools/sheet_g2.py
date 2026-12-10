# G2 evidence: shirt bump clusters in the originals, rescaled to 333 px per head height, next to the G2-A and G2-B layouts.
from PIL import Image, ImageDraw, ImageFont
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
OUT='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/g1/judge1/'
Z=4  # display zoom after rescale
items=[ # (label, file, crop box, head px in that file)
 ('A 9a2d88df her left (lean 23 deg)','9a2d88df-image.jpg',(1935,770,2035,830),404),
 ('A 9a2d88df her right','9a2d88df-image.jpg',(1720,680,1800,725),404),
 ('B 6df88b20 her left','6df88b20-image.png',(612,485,682,520),266),
 ('C f0e82b9e her left (K5 panel)','f0e82b9e-image.png',(1145,3195,1285,3240),567),
]
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
except Exception: F=None
tiles=[]
for lab,f,box,hh in items:
    im=Image.open(U+f).convert('RGB').crop(box); s=333/hh
    w,h=im.size; im=im.resize((max(1,round(w*s*Z)),max(1,round(h*s*Z))),Image.LANCZOS)
    tiles.append((lab+'  (x%.2f to HH 333, then x%d)'%(s,Z),im))
def layout(lab,spacing,nw,nh,bw,bh):
    W,H=80*Z,30*Z; im=Image.new('RGB',(W,H),(246,246,248)); d=ImageDraw.Draw(im); cx,cy=W//2,H//2
    for dx,ww,hh in [(-spacing,bw,bh),(0,nw,nh),(spacing,bw,bh)]:
        x=cx+dx*Z; d.arc([x-ww*Z/2,cy-hh*Z/2,x+ww*Z/2,cy+hh*Z/2],0,180,fill=(20,11,14),width=2*Z//2)
    return (lab,im)
tiles.append(layout('G2-A (RULES): balls +-13, nipple bump 20, ball bumps 12, touching',13,20,18,12,9))
tiles.append(layout('G2-B refined (judge 1): +-23, nipple bump 22x19, ball bumps 12x10, gaps ~6',23,22,19,12,10))
W=max(780,max(t.size[0] for _,t in tiles)+20); H=sum(t.size[1]+28 for _,t in tiles)+50
sh=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(sh); y=10
for lab,t in tiles:
    d.text((10,y),lab,fill=(0,0,0),font=F); y+=20; sh.paste(t,(10,y))
    # 10 px scale ticks (in 333-HH px)
    for k in range(0,t.size[0]//(10*Z)+1): d.line([(10+k*10*Z,y+t.size[1]),(10+k*10*Z,y+t.size[1]+6)],fill=(255,0,255))
    y+=t.size[1]+8
d.text((10,H-30),'Magenta ticks = 10 px at 333 px per head height (the turnaround scale). Originals: centre spacing 19-27, gaps always visible.',fill=(0,0,0),font=F)
sh.save(OUT+'G2_bumps_originals_vs_options.png'); print(sh.size)
