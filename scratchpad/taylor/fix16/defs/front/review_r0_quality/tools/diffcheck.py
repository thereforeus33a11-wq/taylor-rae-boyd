import numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D=T+'/fix16/defs/front'
def L(p,mode=None):
    im=Image.open(p)
    if mode: im=im.convert(mode)
    return np.array(im)
for k in ['bare','clothed']:
    base=L(f'{T}/fix14/front/{k}_v14.png','RGB').astype(int)
    comp=L(f'{D}/{k}_v16defs.png','RGB').astype(int)
    lay=L(f'{D}/{k}_defs_layer.png','RGBA')
    ch=L(f'{D}/{k}_defs_mask.png','L')>0
    diff=(np.abs(base-comp).sum(2)>0)
    a=lay[...,3]>0
    print('==',k,'shape',base.shape,'diff px',diff.sum(),'layer a>0',a.sum(),'change mask',ch.sum())
    print(' diff outside layer alpha:',(diff&~a).sum(),' diff outside change:',(diff&~ch).sum(), ' change outside alpha',(ch&~a).sum(),' alpha outside change',(a&~ch).sum())
    # lightening
    lb=(base*[0.299,0.587,0.114]).sum(2); lc=(comp*[0.299,0.587,0.114]).sum(2)
    print(' max lighten luma', (lc-lb).max(), 'n lighter>=1', ((lc-lb)>=1).sum(), ' any channel up:', ((comp-base)>0).any(2).sum())
    # protect masks
    face=L(f'{T}/fix16/front/measure/allowed_mask.png','L')>127
    chestJ=L(f'{T}/fix16/chest/measure/allowed_mask.png','L')>127
    box=np.zeros_like(diff); box[505:658,625:976]=True
    box2=np.zeros_like(diff); box2[500:659,625:976]=True
    for nm,m in [('face allowed',face),('chest job allowed',chestJ),('chest box 505-657',box),('census box 500-658',box2)]:
        print(f'  {nm}: mask px {m.sum()}, diff inside {(diff&m).sum()}, alpha inside {(a&m).sum()}, mask bbox', [np.where(m.any(0))[0].min(),np.where(m.any(1))[0].min(),np.where(m.any(0))[0].max(),np.where(m.any(1))[0].max()])
    for c in 'ABC':
        try:
            m=L(f'{T}/fix16/chest/{c}/mask.png','L')>127
            ys,xs=np.where(m)
            print(f'  chest cand {c} mask: bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()} alpha inside {(a&m).sum()} diff inside {(diff&m).sum()}')
            for kk in ['bare','clothed']:
                try:
                    m2=L(f'{T}/fix16/chest/{c}/mask_{kk}.png','L')>127
                    if kk==k:
                        ys,xs=np.where(m2); print(f'    mask_{kk}: bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()} alpha inside {(a&m2).sum()}')
                except FileNotFoundError: pass
        except FileNotFoundError: print('  no chest',c)
    # head/neck auto mask in tools
    hn=L(f'{T}/fix16/defs/tools/masks/front_{k}_protect_head_neck.png','L')>127
    print('  tools head_neck mask: diff inside',(diff&hn).sum(),'alpha inside',(a&hn).sum())
    # components of change
    lab,n=ndi.label(ch)
    print('  change components:',n)
    for i,sl in enumerate(ndi.find_objects(lab)):
        print('   ',i+1,'x',sl[1].start,sl[1].stop,'y',sl[0].start,sl[0].stop, 'px',(lab[sl]==i+1).sum())
