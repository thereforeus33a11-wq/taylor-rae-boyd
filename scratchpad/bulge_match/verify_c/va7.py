import numpy as np
from PIL import Image, ImageDraw
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def A(p,m=False):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); return a[:,::-1].copy() if m else a
hrn=A(R+'bulge_match/final/clothed_hisright.png',True); hro=A(R+'fly_closed/final/clothed_hisright.png',True); hl=A(R+'fly_closed/final/clothed_hisleft.png')
def panel(x0,x1,y0,y1,s,lo,hi,name):
    st=lambda a: np.clip((a-lo)/(hi-lo)*255,0,255)
    tiles=[st(hro[y0:y1,x0:x1]),st(hrn[y0:y1,x0:x1]),st(hl[y0:y1,x0-2:x1-2])]
    W=(x1-x0)*s;H=(y1-y0)*s
    out=Image.new('RGB',(W*3+20,H),(255,255,255))
    for i,t in enumerate(tiles):
        im=Image.fromarray(t.astype(np.uint8)).resize((W,H),Image.NEAREST); d=ImageDraw.Draw(im)
        for y in range((y0//20+1)*20,y1,20):
            yy=(y-y0)*s; d.line([(0,yy),(8,yy)],fill=(0,160,255),width=2); d.text((10,yy-6),str(y),fill=(0,160,255))
        out.paste(im,(i*(W+10),0))
    out.save(name); print(name,out.size)
panel(760,980,1080,1340,2,0,110,'hip_panel.png')
panel(820,900,870,1120,3,0,255,'waist_panel.png')
panel(770,860,1270,1350,4,0,80,'z4_panel.png')
