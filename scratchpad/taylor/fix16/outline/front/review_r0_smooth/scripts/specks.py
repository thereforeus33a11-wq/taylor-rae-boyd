import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
out={}
for k in ['bare','clothed']:
    a14=np.array(Image.open(S+f'/fix14/front/{k}_v14.png').convert('RGB')).astype(float)
    a16=np.array(Image.open(S+f'/fix16/outline/front/{k}_v16outline.png').convert('RGB')).astype(float)
    cm=np.array(Image.open(S+f'/fix16/outline/front/{k}_outline_change_mask.png'));cm=(cm if cm.ndim==2 else cm[...,0])>0
    res=[]
    for name,a in [('v14',a14),('v16',a16)]:
        r,g,b=a[...,0],a[...,1],a[...,2]
        L=0.299*r+0.587*g+0.114*b
        # skin: warm, r-b > 60, not ink
        skin=((r-b)>60)&(L>90)
        med=ndi.median_filter(L,size=7)
        rmed=ndi.median_filter(r-b,size=7)
        dev=np.abs(L-med)
        # restrict to skin whose 7x7 neighbourhood is all skin (away from lines)
        core=ndi.binary_erosion(skin,iterations=3)
        cand=core&(dev>9)&ndi.binary_dilation(cm,iterations=2)
        lab,n=ndi.label(cand)
        objs=ndi.find_objects(lab)
        lst=[]
        for i,sl in enumerate(objs):
            sz=(lab[sl]==i+1).sum()
            if sz>=1:
                y=(sl[0].start+sl[0].stop)//2; x=(sl[1].start+sl[1].stop)//2
                lst.append((int(x),int(y),int(sz),round(float(dev[sl][lab[sl]==i+1].max()),1)))
        res.append((name,lst))
    out[k]=res
    for name,lst in res:
        print(k,name,'specks in/near change',len(lst))
    # print v16 specks not present in v14 (no v14 speck within 3px)
    s14=res[0][1]; s16=res[1][1]
    new=[s for s in s16 if not any(abs(s[0]-t[0])<=3 and abs(s[1]-t[1])<=3 for t in s14)]
    print(' new in v16:',len(new))
    for s in sorted(new,key=lambda s:-s[3])[:60]: print('  ',s)
json.dump(out,open(S+'/fix16/outline/front/review_r0_smooth/specks.json','w'))
