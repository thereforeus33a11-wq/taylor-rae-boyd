import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
O=S+'/venice_help/turnaround/final/'; F=S+'/chest_flat/final/'
def segs(p,y):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)[y]
    l=a@[0.299,0.587,0.114]
    bg=(l>140)&(np.abs(a[:,0]-a[:,2])<14)&(np.abs(a[:,0]-a[:,1])<14)
    fg=~bg
    # runs of fg
    runs=[];inr=False
    for x in range(len(fg)):
        if fg[x] and not inr: s=x;inr=True
        if not fg[x] and inr:
            if x-s>3: runs.append((s,x-1))
            inr=False
    return runs
for v in ['hisleft','hisright']:
    print(v)
    for y in [600,640,680,720,760,800,840,880,920,960,1000]:
        print(y,'B',segs(O+f'clothed_{v}.png',y),' A',segs(F+f'clothed_{v}.png',y))
