import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'; M=T+'/fix16/defs/tools/masks'
for k in ['bare','clothed']:
    base=Image.open(f'{T}/fix14/herleft/{k}_v14.png'); comp=Image.open(f'{H}/{k}_v16defs.png')
    print(k, base.mode, base.size, comp.mode, comp.size)
    b=np.asarray(base.convert('RGBA')).astype(int); c=np.asarray(comp.convert('RGBA')).astype(int)
    lay=Image.open(f'{H}/{k}_defs_layer.png').convert('RGBA'); L=np.asarray(lay)
    re=np.asarray(Image.alpha_composite(base.convert('RGBA'),lay)).astype(int)
    print(' recomposite diff px', (np.abs(re-c).max(-1)>0).sum())
    diff=np.abs(b-c).max(-1)>0
    m=np.asarray(Image.open(f'{H}/{k}_defs_mask.png').convert('L'))>0
    print(' changed px', diff.sum(), 'mask px', m.sum(), 'changed outside mask', (diff&~m).sum(), 'layer alpha>0 outside mask', ((L[...,3]>0)&~m).sum())
    ys,xs=np.nonzero(diff); print(' changed bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max())
    print(' changed rows y<473:', diff[:473].sum(), ' layer alpha rows<473:', (L[:473,...,3]>0).sum() if False else (L[:473,:,3]>0).sum())
    for nm in ['protect_head_neck','protect_chest','protect_all']:
        try:
            pm=np.asarray(Image.open(f'{M}/herleft_{k}_{nm}.png').convert('L'))>0
            print(' ',nm,'px',pm.sum(),'changed inside',(diff&pm).sum(), 'bbox', (np.nonzero(pm)[0].min(),np.nonzero(pm)[0].max()) if pm.any() else None)
        except Exception as e: print(' ',nm,e)
    # alpha channel of base
    print(' base alpha unique', np.unique(b[...,3])[:5], 'comp alpha unique', np.unique(c[...,3])[:5])
    # lightened
    lb=b[...,:3]@[0.299,0.587,0.114]; lc=c[...,:3]@[0.299,0.587,0.114]
    print(' max lighten', (lc-lb).max(), ' max darken', (lb-lc).max())
    # components of change
    lab,n=ndi.label(diff,np.ones((3,3)))
    sl=ndi.find_objects(lab)
    print(' components',n)
    for i,s in enumerate(sl):
        cnt=(lab[s]==i+1).sum()
        print('   comp',i+1,'x',s[1].start,s[1].stop-1,'y',s[0].start,s[0].stop-1,'px',cnt)
