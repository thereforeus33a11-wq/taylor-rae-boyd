import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D=T+'/fix16/defs/back'; M=T+'/fix16/defs/tools/masks'
for k in ('bare','clothed'):
    base=np.array(Image.open(f'{T}/fix14/back/{k}_v14.png').convert('RGBA')).astype(int)
    bimg=Image.open(f'{T}/fix14/back/{k}_v14.png'); cimg=Image.open(f'{D}/{k}_v16defs.png')
    print(k,'modes',bimg.mode,cimg.mode,bimg.size,cimg.size, bimg.info.get('icc_profile') is not None, cimg.info.get('icc_profile') is not None)
    comp=np.array(cimg.convert('RGBA')).astype(int)
    diff=(np.abs(base-comp).max(2)>0)
    mask=np.array(Image.open(f'{D}/{k}_defs_mask.png'))>0
    print(' diff px',diff.sum(),'mask px',mask.sum(),'diff outside mask',(diff&~mask).sum(),'alpha diff',(base[...,3]!=comp[...,3]).sum())
    ys,xs=np.nonzero(diff); print(' diff bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max())
    print(' diff rows<446',diff[:446].sum())
    skin=np.array(Image.open(f'{M}/back_{k}_skin.png'))>0
    body=np.array(Image.open(f'{M}/back_{k}_body.png'))>0
    print(' diff outside skin',(diff&~skin).sum(),'outside body',(diff&~body).sum())
    lb=0.299*base[...,0]+0.587*base[...,1]+0.114*base[...,2]
    lc=0.299*comp[...,0]+0.587*comp[...,1]+0.114*comp[...,2]
    print(' lightened>=0.5',((lc-lb)>=0.5).sum(),'max lighten',(lc-lb).max(), 'any channel up', ((comp[...,:3]-base[...,:3])>0).any(2).sum())
    # components
    lab,n=ndi.label(ndi.binary_dilation(diff,iterations=3))
    out=[]
    for i,sl in enumerate(ndi.find_objects(lab)):
        sub=diff[sl]&(lab[sl]==i+1)
        dl=(lb-lc)[sl][sub]
        out.append((sl[1].start,sl[0].start,sl[1].stop,sl[0].stop,int(sub.sum()),round(float(dl.max()),1),round(float(np.median(dl)),1)))
    for o in sorted(out,key=lambda o:o[1]): print('  comp x%d-%d y%d-%d px %d maxdrop %.1f med %.1f'%(o[0],o[2],o[1],o[3],o[4],o[5],o[6]))
    # diff outside skin details
    od=diff&~skin
    if od.any():
        lab2,n2=ndi.label(od); 
        for sl in ndi.find_objects(lab2)[:30]:
            print('   outside-skin x%d-%d y%d-%d n%d'%(sl[1].start,sl[1].stop,sl[0].start,sl[0].stop,(od[sl]).sum()))
