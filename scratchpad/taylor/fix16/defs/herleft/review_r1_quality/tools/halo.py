import numpy as np; from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'; H=T+'/fix16/defs/herleft'
for k in ['bare','clothed']:
    b=np.asarray(Image.open(f'{T}/fix14/herleft/{k}_v14.png').convert('RGB')).astype(float); c=np.asarray(Image.open(f'{H}/{k}_v16defs.png').convert('RGB')).astype(float)
    Lb=b@[0.299,0.587,0.114]; Lc=c@[0.299,0.587,0.114]
    drop=Lb-Lc
    skinlike=((b[...,0]-b[...,2])>45)&(Lb>110)
    # neighbour max drop within 2px
    nmax=ndi.maximum_filter(drop,size=5)
    halo=skinlike&(drop<0.5)&(nmax>=4)
    lab,n=ndi.label(halo,np.ones((3,3)))
    print(k,'unshaded skin px next to >=4 drop:',halo.sum(),'components',n)
    sl=ndi.find_objects(lab)
    big=sorted([( (lab[s]==i+1).sum(), s) for i,s in enumerate(sl)],key=lambda t:-t[0])[:15]
    for cnt,s in big:
        sub=(lab[s]>0)
        print('   px',cnt,'x',s[1].start,s[1].stop-1,'y',s[0].start,s[0].stop-1,'nbr drop max',round(float(nmax[s][sub].max()),1))
