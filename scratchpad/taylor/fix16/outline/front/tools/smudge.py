import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import cv2
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
F16='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/'
face=np.array(Image.open(F16+'front/measure/allowed_mask.png'))>0
chest=np.array(Image.open(F16+'chest/measure/allowed_mask.png'))>0
for name in ['clothed','bare']:
    rgb=np.array(Image.open(B+name+'_v14.png').convert('RGB'))
    hsv=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV).astype(float)  # H 0-180
    H,S,V=hsv[...,0]*2,hsv[...,1]/255,hsv[...,2]/255
    a=rgb.astype(int)
    lum=0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
    bg=np.abs(a-200).max(2)<=12
    ink=lum<100
    # skin: hue 5-35 deg, S 0.2-0.75, V>0.45
    skin=(H>=4)&(H<=40)&(S>0.18)&(V>0.45)
    skin_c=ndi.binary_closing(skin,iterations=4)
    region=ndi.binary_erosion(ndi.binary_fill_holes(skin_c),iterations=6)&~face&~chest
    # anomaly: inside skin region but hue in purple/blue range (>200 or <0) or very low sat grey, and not ink, not hair? (hair hue ~40-45)
    anom=region&~ink&( ((H>200)|(H<2)) & (S>0.03) | ((S<0.14)&(V>0.35)&(V<0.85)) )
    anom=ndi.binary_opening(anom,iterations=1)
    l,k=ndi.label(anom)
    objs=ndi.find_objects(l); sizes=ndi.sum(anom,l,range(1,k+1))
    items=[(int(s),o[1].start,o[0].start,o[1].stop,o[0].stop) for s,o in zip(sizes,objs) if s>=15]
    items.sort(key=lambda t:-t[0])
    print(name,len(items))
    for it in items[:40]: print('  ',it)
    # also local hue deviation from smoothed hue (blotches)
    vis=(rgb*0.5+127).astype(np.uint8); vis[anom]=[255,0,255]
    Image.fromarray(vis[400:2450,420:1200]).resize((390,1025)).save(F16+'outline/front/census/smudge_%s.png'%name)
