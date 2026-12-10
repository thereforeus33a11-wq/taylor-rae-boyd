import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import colorsys, sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/herleft/tools')
import scan
O='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/herleft/census/'
for nm in ['clothed_v14.png','bare_v14.png']:
    a=scan.load(nm); bg=scan.bgmask(a); L=scan.lum(a)
    r,g,b=a[...,0]/255,a[...,1]/255,a[...,2]/255
    mx=np.maximum(np.maximum(r,g),b); mn=np.minimum(np.minimum(r,g),b)
    sat=(mx-mn)/(mx+1e-6)
    d=mx-mn+1e-6
    h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60
    ink=L<90
    dist=ndi.distance_transform_edt(~ink)
    fig=~bg
    # local median colour
    med=np.stack([ndi.median_filter(a[...,c],size=21) for c in range(3)],-1)
    dev=np.abs(a-med).sum(-1)
    # anomalies: in figure, >6px from ink, not bg
    interior=fig&(dist>6)
    green=interior&(h>38)&(h<100)&(sat>0.06)&(L>90)&(L<235)
    grey=interior&(sat<0.10)&(L>100)&(L<235)
    out=(a*0.45+255*0.55).astype(np.uint8)
    out[green]=[0,170,0]
    out[grey]=[0,90,255]
    Image.fromarray(out).crop((600,440,1140,2440)).save(O+f'anom_{nm[:-4]}.png')
    # also dev map
    dv=np.clip(dev*3,0,255).astype(np.uint8)
    dv[~interior]=0
    Image.fromarray(255-dv).crop((600,440,1140,2440)).save(O+f'dev_{nm[:-4]}.png')
    print(nm,'green',green.sum(),'grey',grey.sum())
