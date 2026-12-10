import sys, numpy as np
from PIL import Image, ImageOps
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
side=sys.argv[8] if len(sys.argv)>8 else 'hisright'
B=Image.open(R+'fly_closed/final/clothed_'+side+'.png').convert('RGB')
A=Image.open(R+'bulge_match/final/clothed_'+side+'.png').convert('RGB')
other='hisleft' if side=='hisright' else 'hisright'
L=ImageOps.mirror(Image.open(R+'fly_closed/final/clothed_'+other+'.png').convert('RGB'))
x0,y0,x1,y1=[int(v) for v in sys.argv[1:5]]; s=float(sys.argv[5]); out=sys.argv[6]; g=float(sys.argv[7])
cs=[]
for im in (B,A,L):
    a=np.asarray(im.crop((x0,y0,x1,y1))).astype(float)/255
    a=(a**g*255).clip(0,255).astype(np.uint8)
    cs.append(Image.fromarray(a))
w,h=cs[0].size; W=int(w*s); H=int(h*s)
c=Image.new('RGB',(3*W+16,H),(255,255,255))
for i,im in enumerate(cs): c.paste(im.resize((W,H),Image.NEAREST),(i*(W+8),0))
c.save(R+'bulge_match/verify_f/'+out)
