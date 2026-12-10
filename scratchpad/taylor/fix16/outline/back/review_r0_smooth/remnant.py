import numpy as np, cv2, sys, json
from PIL import Image
from scipy import ndimage as ndi
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
B=SCR+'/fix16/outline/back/'
kind=sys.argv[1]
v16=np.array(Image.open(B+f'{kind}_v16outline.png').convert('RGB')).astype(int)
v14=np.array(Image.open(SCR+f'/fix14/back/{kind}_v14.png').convert('RGB')).astype(int)
m=np.array(Image.open(B+f'{kind}_outline_change_mask.png').convert('L'))>0
L=(0.299*v16[...,0]+0.587*v16[...,1]+0.114*v16[...,2])
ring=ndi.binary_dilation(m,iterations=4)&~m
# band-like: blue >= red  (skin has r>>b), not background grey (|r-g|,|g-b| small & L~202)
r,g,b=v16[...,0],v16[...,1],v16[...,2]
bg=(np.abs(r-203)<6)&(np.abs(g-202)<6)&(np.abs(b-202)<6)
bandlike=(b>=r-8)&(L>110)&~bg
# pale vs local: L exceeds 9x9 median by > 18
med=ndi.median_filter(L,size=9)
pale=(L-med>18)
cand=ring&(bandlike|pale)
lab,n=ndi.label(cand,structure=np.ones((3,3)))
out=[]
for i,sl in enumerate(ndi.find_objects(lab)):
    area=(lab[sl]==i+1).sum()
    if area<3: continue
    ys,xs=sl
    out.append(dict(bbox=[xs.start,ys.start,xs.stop-1,ys.stop-1],area=int(area),band=int((bandlike[sl]&(lab[sl]==i+1)).sum()),pale=int((pale[sl]&(lab[sl]==i+1)).sum())))
out.sort(key=lambda d:-d['area'])
print(kind,len(out))
for d in out[:60]: print(d)
json.dump(out,open(f'remnant_{kind}.json','w'))
