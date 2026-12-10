import numpy as np, sys
from PIL import Image, ImageDraw
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fly_closed/final/'
def load(p,m=False):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    return a[:,::-1].copy() if m else a
A=load(D+'clothed_hisleft.png'); B=load(D+'clothed_hisright.png',True)
S=np.zeros_like(B); S[:,:-5]=B[:,5:]
which=sys.argv[1]; out=sys.argv[2]
x0,x1,y0,y1=[int(v) for v in sys.argv[3].split(',')]
sc=int(sys.argv[4]) if len(sys.argv)>4 else 6
src={'A':A,'S':S}[which] if which in 'AS' else np.asarray(Image.open(which).convert('RGB')).astype(float)
c=(255*(src[y0:y1,x0:x1]/255)**0.5).clip(0,255).astype(np.uint8)
im=Image.fromarray(c).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
d=ImageDraw.Draw(im)
for x in range(x0 - x0%10 + 10, x1, 10):
    d.line([((x-x0)*sc,0),((x-x0)*sc,6)],fill=(255,0,0)); d.text(((x-x0)*sc+1,8),str(x),fill=(255,60,60))
for y in range(y0 - y0%10 + 10, y1, 10):
    d.line([(0,(y-y0)*sc),(6,(y-y0)*sc)],fill=(0,255,0)); d.text((8,(y-y0)*sc-5),str(y),fill=(60,255,60))
im.save(out)
