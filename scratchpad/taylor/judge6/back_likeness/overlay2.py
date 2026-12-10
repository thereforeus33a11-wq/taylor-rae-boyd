import numpy as np, cv2
from PIL import Image
TOP={'front':79,'s0':77,'s1':94,'s10':72,'q0':74}
SOLE={'front':2415,'s0':2437,'s1':2407,'s10':2428,'q0':1963}
def leg_center(m, c, H):
    xs=[]
    for f in np.arange(0.6,0.9,0.02):
        y=int(c+f*H); r=np.where(m[y])[0]; xs.append((r.min()+r.max())/2)
    return np.median(xs)
fm=np.load('front_mask.npy'); fc=TOP['front']; FH=SOLE['front']-fc; fcx=leg_center(fm,fc,FH)
def edges(m): 
    m=m.astype(np.uint8)
    return (cv2.morphologyEx(m,cv2.MORPH_GRADIENT,np.ones((5,5),np.uint8))>0)
fe=edges(fm)
tiles=[]
for k in ['s0','s1','s10','q0']:
    m=np.load(k+'_mask.npy'); c=TOP[k]; H=SOLE[k]-c; cx=leg_center(m,c,H); sc=FH/H
    M=np.float32([[sc,0,fcx-cx*sc],[0,sc,fc-c*sc]])
    mm=cv2.warpAffine(m.astype(np.uint8),M,(fm.shape[1],fm.shape[0]),flags=cv2.INTER_NEAREST)>0
    ce=edges(mm)
    rgb=np.full(fm.shape+(3,),255,np.uint8)
    rgb[fm]=(225,225,225)
    rgb[fe]=(0,120,255); rgb[ce]=(230,30,30); rgb[fe&ce]=(0,0,0)
    crop=Image.fromarray(rgb).crop((380,800,1320,2000))
    tiles.append(crop.resize((crop.width//2,crop.height//2)))
W=sum(t.width for t in tiles)+30; s=Image.new('RGB',(W,tiles[0].height),'white'); x=0
for t in tiles: s.paste(t,(x,0)); x+=t.width+10
s.save('overlay_legs.png'); print(s.size)
