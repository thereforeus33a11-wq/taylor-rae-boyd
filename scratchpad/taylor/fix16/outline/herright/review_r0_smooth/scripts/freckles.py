import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=SCR+'/fix16/outline/herright'
out={}
for k in ['bare','clothed']:
    a=np.array(Image.open(f'{R}/{k}_v16outline.png').convert('RGB')).astype(float)
    b=np.array(Image.open(f'{SCR}/fix14/herright/{k}_v14.png').convert('RGB')).astype(float)
    cm=np.array(Image.open(f'{R}/{k}_outline_change_mask.png').convert('L'))>0
    L14=b@[.299,.587,.114]; L16=a@[.299,.587,.114]
    m14=ndi.median_filter(L14,11); m16=ndi.median_filter(L16,11)
    c14=m14-L14; c16=m16-L16
    ink14=ndi.binary_dilation(L14<70,iterations=3)
    skin14=((b[...,0]-b[...,2])>35)&(L14>85)
    dots=(c14>14)&skin14&~ink14
    lab,n=ndi.label(dots)
    res=[]
    for i,sl in enumerate(ndi.find_objects(lab)):
        m=lab[sl]==i+1; area=int(m.sum())
        if area<3 or area>40: continue
        if not cm[sl][m].any(): continue
        con14=c14[sl][m].max(); con16=c16[sl][m].max()
        if con16 < 0.4*con14:
            res.append(dict(x0=sl[1].start,y0=sl[0].start,x1=sl[1].stop,y1=sl[0].stop,area=area,con14=round(float(con14),1),con16=round(float(con16),1)))
    out[k]=res
    print(k,len(res))
    for r in res: print('  ',r)
json.dump(out,open(f'{R}/review_r0_smooth/freckles_removed.json','w'),indent=1)
