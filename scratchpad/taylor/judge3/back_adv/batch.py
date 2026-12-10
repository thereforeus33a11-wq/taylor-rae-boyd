import sys, os
from PIL import Image
V='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v2/'
names = sys.argv[1].split(',')
regions = {
 'head': (0.33,0.0,0.70,0.30, 1.5),
 'waist': (0.33,0.38,0.70,0.58, 2.0),
 'hands': (0.20,0.45,0.80,0.62, 1.2),
 'feet': (0.25,0.88,0.75,1.0, 1.5),
}
for n in names:
    im = Image.open(V+n+'.png').convert('RGB')
    W,H = im.size
    for r,(a,b,c,d,s) in regions.items():
        cr = im.crop((int(a*W),int(b*H),int(c*W),int(d*H)))
        cr = cr.resize((int(cr.width*s),int(cr.height*s)), Image.LANCZOS)
        cr.save(f'{n}_{r}.png')
print('done')
