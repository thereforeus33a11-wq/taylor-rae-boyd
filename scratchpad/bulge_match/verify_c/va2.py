import numpy as np
from PIL import Image, ImageDraw
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def A(p,m=False):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); return a[:,::-1].copy() if m else a
hl=A(R+'fly_closed/final/clothed_hisleft.png'); hrn=A(R+'bulge_match/final/clothed_hisright.png',True); hro=A(R+'fly_closed/final/clothed_hisright.png',True)
S=np.zeros_like(hl); S[:,2:]=hl[:,:-2]  # S(xm)=hl(xm-2)
same=(np.abs(hrn-S).max(2)<=3)
ch=np.load('ch_hisright.npy')[:,::-1]
print('changed px', ch.sum(), 'of which == S within 3:', (same&ch).sum())
# per 20-row block: fraction of changed px equal to S
for y0 in range(820,1480,40):
    c=ch[y0:y0+40]; s=same[y0:y0+40]
    print(y0, 'changed',c.sum(),'==S',(c&s).sum())
x0,x1,y0,y1=820,1010,790,1080; s=3
tiles=[hl[y0:y1,x0-2:x1-2],hrn[y0:y1,x0:x1],hro[y0:y1,x0:x1]]
W=(x1-x0)*s;H=(y1-y0)*s
out=Image.new('RGB',(W*3+20,H),(255,255,255))
for i,t in enumerate(tiles):
    im=Image.fromarray(t.astype(np.uint8)).resize((W,H),Image.NEAREST); d=ImageDraw.Draw(im)
    for y in range(800,1080,20):
        yy=(y-y0)*s; d.line([(0,yy),(10,yy)],fill=(0,0,255),width=2); d.text((12,yy-6),str(y),fill=(0,0,255))
    out.paste(im,(i*(W+10),0))
out.save('elbow_zoom.png'); print(out.size)
