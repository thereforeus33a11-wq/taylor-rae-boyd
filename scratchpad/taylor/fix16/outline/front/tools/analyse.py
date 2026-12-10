import sys, json
from PIL import Image
import numpy as np
from scipy import ndimage as ndi
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
F16='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/'
face=np.array(Image.open(F16+'front/measure/allowed_mask.png'))>0
chest=np.array(Image.open(F16+'chest/measure/allowed_mask.png'))>0
excl=ndi.binary_dilation(face|chest,iterations=3)
out={}
for name in ['clothed','bare']:
    a=np.array(Image.open(B+name+'_v14.png').convert('RGB')).astype(int)
    r,g,b=a[...,0],a[...,1],a[...,2]
    lum=(0.299*r+0.587*g+0.114*b)
    mx=a.max(2); mn=a.min(2)
    near_bg=(np.abs(a-200).max(2)<=9)
    lab,n=ndi.label(near_bg)
    # bg = components touching border
    border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    bg=np.isin(lab,list(border))
    ink=(lum<70)&((mx-mn)<45)
    band=(b-r>=6)&(lum>140)&(mn>130)
    light_fringe=(~bg)&(mx-mn<10)&(lum>207)
    # band touching bg (8-neigh)
    bgd=ndi.binary_dilation(bg,structure=np.ones((3,3)))
    halo_band=band&bgd&~excl
    hf=light_fringe&bgd&~excl
    res={}
    for key,m in (('band_touching_bg',halo_band),('light_fringe',hf)):
        l,k=ndi.label(m,structure=np.ones((3,3)))
        objs=ndi.find_objects(l)
        sizes=ndi.sum(m,l,range(1,k+1))
        items=[]
        for i,s in enumerate(sizes):
            if s>=6:
                sl=objs[i]
                items.append((int(s),sl[1].start,sl[0].start,sl[1].stop,sl[0].stop))
        items.sort(key=lambda t:-t[0])
        res[key]={'total_px':int(m.sum()),'n_comp':int(k),'big':items[:60]}
    out[name]=res
    np.save(F16+'outline/front/tools/%s_masks.npy'%name, np.stack([bg,ink,band,halo_band,hf]))
json.dump(out,open(F16+'outline/front/tools/halo_report.json','w'),indent=1)
for name in out:
    for key in out[name]:
        print(name,key,out[name][key]['total_px'],out[name][key]['n_comp'])
        for it in out[name][key]['big'][:40]:
            print('   ',it)
