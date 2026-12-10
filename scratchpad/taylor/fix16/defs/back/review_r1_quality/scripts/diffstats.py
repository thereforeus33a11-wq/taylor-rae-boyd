import sys, numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
for kind in ['bare','clothed']:
    base=np.array(Image.open(f'{T}/fix14/back/{kind}_v14.png').convert('RGB')).astype(int)
    comp=np.array(Image.open(f'{T}/fix16/defs/back/{kind}_v16defs.png').convert('RGB')).astype(int)
    raw=Image.open(f'{T}/fix14/back/{kind}_v14.png'); raw2=Image.open(f'{T}/fix16/defs/back/{kind}_v16defs.png')
    print('==',kind,raw.mode,raw.size,raw2.mode,raw2.size)
    diff=np.any(base!=comp,-1)
    fm=dl.figure_masks(base.astype(np.uint8))
    print('fm keys',list(fm.keys()))
    skin=np.array(Image.open(f'{T}/fix16/defs/tools/masks/back_{kind}_skin.png').convert('L'))>127
    body=np.array(Image.open(f'{T}/fix16/defs/tools/masks/back_{kind}_body.png').convert('L'))>127
    print('changed px',diff.sum(),'outside skin mask',(diff&~skin).sum(),'outside body',(diff&~body).sum(), 'y<446',diff[:446].sum())
    for k,m in fm.items():
        if m.dtype==bool: print('  changed in fm',k,(diff&m).sum())
    L0=dl.luma(base.astype(float)); L1=dl.luma(comp.astype(float))
    d=L0-L1
    lab,n=ndi.label(cv2.dilate(diff.astype(np.uint8),np.ones((9,9),np.uint8)))
    for i in range(1,n+1):
        s=(lab==i)&diff
        ys,xs=np.nonzero(s)
        print('  comp',i,'bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max(),'px',s.sum(),'max luma drop %.1f'%d[s].max(),'min %.1f'%d[s].min())
    # changed pixels outside skin: what are they in base?
    o=diff&~skin
    if o.sum():
        ys,xs=np.nonzero(o)
        print('  outside-skin changed: luma base median %.0f, min %.0f max %.0f; max drop %.1f'%(np.median(L0[o]),L0[o].min(),L0[o].max(),d[o].max()))
        # dark ink pixels darkened
        dk=o&(L0<100)
        print('  of which dark base (L<100):',dk.sum(),'max drop %.1f'%(d[dk].max() if dk.sum() else 0))
        # blue pixels (denim or rim) changed?
        b=base[...,2]>base[...,0]+10
        print('  changed bluish pixels:',(diff&b).sum())
