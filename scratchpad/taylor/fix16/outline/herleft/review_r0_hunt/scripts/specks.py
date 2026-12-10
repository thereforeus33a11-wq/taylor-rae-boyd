import numpy as np
from PIL import Image
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=S+'/fix16/outline/herleft'
def lum(x): return 0.299*x[...,0]+0.587*x[...,1]+0.114*x[...,2]
for k in ['bare','clothed']:
    a=np.array(Image.open(S+f'/fix14/herleft/{k}_v14.png').convert('RGB')).astype(float)
    b=np.array(Image.open(H+f'/{k}_v16outline.png').convert('RGB')).astype(float)
    m=np.array(Image.open(H+f'/{k}_outline_change_mask.png'))>0
    out=[]
    for name,img in (('v14',a),('v16',b)):
        L=lum(img)
        med=ndi.median_filter(L,size=5)
        # chroma outlier too
        cm=np.stack([ndi.median_filter(img[...,c],size=5) for c in range(3)],-1)
        cd=np.abs(img-cm).max(-1)
        bright=(L-med>22)
        lab,n=ndi.label(bright)
        sizes=ndi.sum(bright,lab,range(1,n+1))
        objs=ndi.find_objects(lab)
        res=[]
        for i,sl in enumerate(objs):
            if sizes[i]<=6:
                cy=(sl[0].start+sl[0].stop)//2; cx=(sl[1].start+sl[1].stop)//2
                res.append((cx,cy,int(sizes[i]),float((L-med)[sl].max())))
        out.append(res)
    v14set=set((x//3,y//3) for x,y,_,_ in out[0])
    newb=[r for r in out[1] if m[r[1],r[0]] or m[max(r[1]-1,0):r[1]+2,max(r[0]-1,0):r[0]+2].any()]
    print(k,'bright specks v14',len(out[0]),'v16',len(out[1]),'v16 in change mask',len(newb))
    for r in sorted(newb,key=lambda r:(r[1],r[0])):
        print('   x%d y%d n%d d%.0f'%r)
