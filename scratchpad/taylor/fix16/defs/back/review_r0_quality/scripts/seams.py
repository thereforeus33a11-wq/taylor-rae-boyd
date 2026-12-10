import numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
for k in ('bare','clothed'):
    b=np.array(Image.open(f'{T}/fix14/back/{k}_v14.png').convert('RGB')).astype(float)
    c=np.array(Image.open(f'{T}/fix16/defs/back/{k}_v16defs.png').convert('RGB')).astype(float)
    L=lambda a:0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
    lb,lc=L(b),L(c); d=lb-lc
    ink=np.array(Image.open(f'{T}/fix16/defs/back/out/back_{k}_defs_ink.png').convert('RGBA'))[...,3]>0
    seam=np.zeros(d.shape,bool)
    for ax in (0,1):
        dd=np.abs(np.diff(d,axis=ax)); db=np.abs(np.diff(lb,axis=ax))
        both_light=np.minimum(np.delete(lb,-1,axis=ax),np.roll(lb,-1,axis=ax)[:-1] if ax==0 else np.roll(lb,-1,axis=ax)[:,:-1])>110
        s=(dd>=6)&(db<5)&both_light
        if ax==0: seam[:-1]|=s
        else: seam[:,:-1]|=s
    seam&=~ndi.binary_dilation(ink,iterations=2)   # ignore the drawn line strokes themselves
    lab,n=ndi.label(ndi.binary_dilation(seam,iterations=2))
    print(k,'seam px',seam.sum())
    for sl in ndi.find_objects(lab):
        m=seam[sl]
        if m.sum()<3: continue
        print('   x%d-%d y%d-%d n=%d max step %.0f'%(sl[1].start,sl[1].stop,sl[0].start,sl[0].stop,m.sum(),0))
