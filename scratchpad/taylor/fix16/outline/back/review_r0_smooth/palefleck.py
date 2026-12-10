import numpy as np, sys, json
from PIL import Image
from scipy import ndimage as ndi
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
B=SCR+'/fix16/outline/back/'
kind=sys.argv[1]
def load(p): return np.array(Image.open(p).convert('RGB')).astype(int)
res={}
for tag,img in [('v16',load(B+f'{kind}_v16outline.png')),('v14',load(SCR+f'/fix14/back/{kind}_v14.png'))]:
    m=np.array(Image.open(B+f'{kind}_outline_change_mask.png').convert('L'))>0
    r,g,b=img[...,0],img[...,1],img[...,2]
    L=0.299*r+0.587*g+0.114*b
    skin=(r-b>35)
    med=ndi.median_filter(L,size=7)
    pale=skin&(L-med>10)
    zone=ndi.binary_dilation(m,iterations=2)
    lab,n=ndi.label(pale&zone,structure=np.ones((3,3)))
    out=[]
    for i,sl in enumerate(ndi.find_objects(lab)):
        comp=lab[sl]==i+1; area=comp.sum()
        if area<4: continue
        ys,xs=sl; h=ys.stop-ys.start; w=xs.stop-xs.start
        out.append(dict(bbox=[xs.start,ys.start,xs.stop-1,ys.stop-1],area=int(area),elong=round(max(h,w)/max(1,min(h,w)),1),dL=round(float((L-med)[sl][comp].mean()),1)))
    out.sort(key=lambda d:-d['area']*d['dL'])
    res[tag]=out
    print(tag,len(out))
    for d in out[:40]: print(' ',d)
json.dump(res,open(f'palefleck_{kind}.json','w'))
