import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
O='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/front/census/'
import colorsys
for name in ['clothed','bare']:
    a=np.array(Image.open(B+name+'_v14.png').convert('RGB')).astype(float)
    lum=0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
    ink=lum<95
    dt=ndi.distance_transform_edt(ink)
    sk=skeletonize(ink)
    w=2*dt*sk  # approx width (pixel centres)
    base=(a*0.35+255*0.65).astype(np.uint8)
    out=base.copy()
    ys,xs=np.nonzero(sk)
    ww=w[ys,xs]
    # colour: <2 blue, 3 cyan, 4 green, 5 yellow, 6 orange, >=7 red
    def col(v):
        t=np.clip((v-1.5)/6.0,0,1)
        h=(1-t)*0.66
        r,g,b=colorsys.hsv_to_rgb(h,1,0.95)
        return (int(r*255),int(g*255),int(b*255))
    for y,x,v in zip(ys,xs,ww):
        c=col(v)
        out[max(0,y-1):y+2,max(0,x-1):x+2]=c
    Image.fromarray(out).save(O+'widthmap_%s.png'%name)
    # stats per region
    print(name,'skeleton px',len(ww),'median width %.2f'%np.median(ww),'p10 %.2f p90 %.2f'%(np.percentile(ww,10),np.percentile(ww,90)))
