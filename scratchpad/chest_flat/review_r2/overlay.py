import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
O=S+'/venice_help/turnaround/final/'; F=S+'/chest_flat/final/'
for v,box in [('front',(600,580,1080,860)),('hisleft',(560,560,880,880)),('hisright',(800,540,1100,860))]:
    A=np.asarray(Image.open(O+f'clothed_{v}.png').convert('RGB')).astype(int)
    B=np.asarray(Image.open(F+f'clothed_{v}.png').convert('RGB')).astype(int)
    d=np.abs(A-B).max(2)
    ov=(B*0.55).astype(np.uint8)
    ov[(d>0)&(d<=8)]=[255,220,0]
    ov[d>8]=[255,0,0]
    x0,y0,x1,y1=box
    c=Image.fromarray(ov[y0:y1,x0:x1]); c=c.resize((c.width*2,c.height*2),Image.NEAREST); c.save(f'ov_{v}.png')
