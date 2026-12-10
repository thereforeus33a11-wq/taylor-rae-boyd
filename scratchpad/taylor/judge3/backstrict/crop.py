import sys
from PIL import Image
import glob, os
out='judge3/backstrict'
fs=sorted(glob.glob('v2/n21back__*.png'))
regions={'head':(0.28,0.0,0.72,0.22),'torso':(0.22,0.15,0.78,0.42),'hips':(0.25,0.36,0.75,0.58),'feet':(0.25,0.86,0.75,1.0)}
for k,f in enumerate(fs):
    im=Image.open(f).convert('RGB')
    W,H=im.size
    for name,(a,b,c,d) in regions.items():
        cr=im.crop((int(a*W),int(b*H),int(c*W),int(d*H)))
        s=2 if name!='torso' else 1.5
        cr=cr.resize((int(cr.width*s),int(cr.height*s)),Image.LANCZOS)
        cr.save(f'{out}/c{k:02d}_{name}.png')
