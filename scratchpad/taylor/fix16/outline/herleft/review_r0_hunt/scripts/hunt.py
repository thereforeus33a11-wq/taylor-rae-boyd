import numpy as np
from PIL import Image
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=S+'/fix16/outline/herleft'
for k in ['bare','clothed']:
    a=np.array(Image.open(S+f'/fix14/herleft/{k}_v14.png').convert('RGB')).astype(int)
    b=np.array(Image.open(H+f'/{k}_v16outline.png').convert('RGB')).astype(int)
    m=np.array(Image.open(H+f'/{k}_outline_change_mask.png'))>0
    diff=(np.abs(a-b).sum(2)>0)
    print(k,'diff px',diff.sum(),'outside mask',(diff&~m).sum())
    # (b) old whitish band colour next to new band colour, in v16
    old=(np.abs(b-np.array([199,193,197])).max(2)<=7)
    new=(np.abs(b-np.array([176,185,197])).max(2)<=4)
    near_new=ndi.binary_dilation(new,iterations=3)
    seam=old&near_new
    lab,n=ndi.label(ndi.binary_dilation(seam,iterations=3))
    print(' old-band-next-to-new comps',n)
    for i,sl in enumerate(ndi.find_objects(lab)):
        cnt=seam[sl].sum()
        if cnt>=3:
            print('   box x%d-%d y%d-%d n=%d'%(sl[1].start,sl[1].stop,sl[0].start,sl[0].stop,cnt))
