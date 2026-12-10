import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
F=T+'/fix16/defs/front'
def L(p,mode=None):
    im=Image.open(p); 
    return np.array(im.convert(mode)) if mode else np.array(im)
face=L(T+'/fix16/front/measure/allowed_mask.png','L')>127
print('face mask px',face.sum(), 'bbox', np.argwhere(face).min(0), np.argwhere(face).max(0))
chestm={}
for n in ['mask_v16chest.png','mask_bare_v16chest.png','mask_clothed_v16chest.png','mask_clothed_v16chest_shade0.png']:
    try:
        m=L(T+'/fix16/chest/'+n,'L')>127; chestm[n]=m
        a=np.argwhere(m); print(n,m.sum(),'bbox',a.min(0),a.max(0))
    except Exception as e: print(n,e)
box=np.zeros(face.shape,bool); box[500:659,625:976]=True
chestm['census_box_625_500_975_658']=box
for k in ['bare','clothed']:
    base=L(T+f'/fix14/front/{k}_v14.png','RGBA'); comp=L(F+f'/{k}_v16defs.png','RGBA')
    lay=L(F+f'/{k}_defs_layer.png','RGBA'); mask=L(F+f'/{k}_defs_mask.png','L')>127
    print('==',k, base.shape, comp.shape, 'base alpha uniq', np.unique(base[...,3])[:5])
    diff=(base!=comp).any(-1)
    A=lay[...,3]>0
    print('diff px',diff.sum(),'layer alpha>0',A.sum(),'mask',mask.sum())
    print('diff outside layerA',(diff&~A).sum(),'diff outside mask',(diff&~mask).sum(),'mask!=A',(mask!=A).sum())
    # recomposite
    rc=np.array(Image.alpha_composite(Image.fromarray(base),Image.fromarray(lay)))
    print('recomposite mismatch',(rc!=comp).any(-1).sum())
    print('diff in face',(diff&face).sum(),'layerA in face',(A&face).sum())
    # distance of change to face mask
    dface=ndi.distance_transform_edt(~face)
    print('min dist change->face',dface[A].min() if A.any() else None)
    for n,m in chestm.items():
        dm=ndi.distance_transform_edt(~m)
        print('  chest',n,'diff in',(diff&m).sum(),'A in',(A&m).sum(),'min dist',round(float(dm[A].min()),1))
    # lightening
    lb=(0.299*base[...,0]+0.587*base[...,1]+0.114*base[...,2]); lc=(0.299*comp[...,0]+0.587*comp[...,1]+0.114*comp[...,2])
    print('lightened>=1',((lc-lb)>=1).sum(),'max lighten',(lc-lb).max())
    # components of change
    lab,n=ndi.label(A, structure=np.ones((3,3)))
    sl=ndi.find_objects(lab)
    print('components',n)
    for i,s in enumerate(sl):
        print('   comp',i+1,'x',s[1].start,s[1].stop-1,'y',s[0].start,s[0].stop-1,'px',(lab[s]==i+1).sum())
