import numpy as np, sys, json
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'
out={}
for k in ['bare','clothed']:
    b=Image.open(f'{T}/fix14/herleft/{k}_v14.png').convert('RGBA')
    d=Image.open(f'{H}/{k}_defs_layer.png').convert('RGBA')
    l=Image.open(f'{H}/{k}_defs_light_layer.png').convert('RGBA')
    wl=Image.open(f'{H}/{k}_defs_layer_with_light.png').convert('RGBA')
    fin=Image.open(f'{H}/{k}_v16defs.png').convert('RGBA')
    B=np.array(b).astype(int); F=np.array(fin).astype(int)
    c1=Image.alpha_composite(Image.alpha_composite(b,d),l)
    c2=Image.alpha_composite(Image.alpha_composite(b,l),d)
    c3=Image.alpha_composite(b,wl)
    r={}
    r['final_vs_dark_then_light']=int((np.array(c1).astype(int)!=F).any(2).sum())
    r['final_vs_light_then_dark']=int((np.array(c2).astype(int)!=F).any(2).sum())
    r['final_vs_withlight']=int((np.array(c3).astype(int)!=F).any(2).sum())
    diff=(B!=F).any(2)
    m=np.array(Image.open(f'{H}/{k}_defs_mask.png').convert('L'))>0
    r['changed_px']=int(diff.sum()); r['changed_outside_mask']=int((diff&~m).sum())
    r['mask_px']=int(m.sum())
    r['changed_rows_lt_473']=int(diff[:473].sum())
    ys,xs=np.nonzero(diff); r['bbox']=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    # alpha check
    DA=np.array(d)[...,3]; LA=np.array(l)[...,3]
    r['dark_alpha_px']=int((DA>0).sum()); r['light_alpha_px']=int((LA>0).sum()); r['overlap']=int(((DA>0)&(LA>0)).sum())
    lum=lambda A:0.299*A[...,0]+0.587*A[...,1]+0.114*A[...,2]
    dl=lum(F)-lum(B)
    light=dl>=2
    ly,lx=np.nonzero(light)
    rimbox=(lx>=938)&(lx<=972)&(ly>=1284)&(ly<=1296)
    tuftbox=(lx>=656)&(lx<=700)&(ly>=1026)&(ly<=1152)
    r['lightened_px']=int(light.sum()); r['lightened_outside_boxes']=int((~(rimbox|tuftbox)).sum())
    # changes on far-leg region / head
    lab,n=ndi.label(diff,structure=np.ones((3,3)))
    comps=[]
    for i,sl in enumerate(ndi.find_objects(lab),1):
        cnt=int((lab[sl]==i).sum())
        comps.append([int(sl[1].start),int(sl[0].start),int(sl[1].stop-1),int(sl[0].stop-1),cnt])
    comps.sort(key=lambda c:(c[1],c[0]))
    r['components']=comps
    # max abs change
    r['max_dark_delta']=float(-dl.min()); r['max_light_delta']=float(dl.max())
    out[k]=r
# bare vs clothed diff on identical base pixels
Bb=np.array(Image.open(f'{T}/fix14/herleft/bare_v14.png').convert('RGBA')).astype(int)
Bc=np.array(Image.open(f'{T}/fix14/herleft/clothed_v14.png').convert('RGBA')).astype(int)
Fb=np.array(Image.open(f'{H}/bare_v16defs.png').convert('RGBA')).astype(int)
Fc=np.array(Image.open(f'{H}/clothed_v16defs.png').convert('RGBA')).astype(int)
same=(Bb==Bc).all(2)
dd=same&(Fb!=Fc).any(2)
ys,xs=np.nonzero(dd)
out['bare_vs_clothed_on_identical_base']=int(dd.sum())
if len(xs): out['bvc_bbox']=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
# changed where base differs between kinds
ch_b=(Bb!=Fb).any(2); ch_c=(Bc!=Fc).any(2)
out['changed_in_bare_not_clothed']=int((ch_b&~ch_c).sum()); out['changed_in_clothed_not_bare']=int((ch_c&~ch_b).sum())
json.dump(out,open(sys.argv[1],'w'),indent=1)
for k in ['bare','clothed']:
    r=dict(out[k]); comps=r.pop('components'); print(k,r); print(' ncomp',len(comps)); 
    for c in comps: print('  ',c)
print({k:v for k,v in out.items() if k not in ('bare','clothed')})
