import numpy as np
from PIL import Image
L = {'front':(107,2415),'s0':(111,2437),'s1':(122,2407),'s10':(98,2428),'q0':(96,1963)}
def leg_center(m, crown, H):
    xs=[]
    for f in np.arange(0.6,0.9,0.02):
        y=int(crown+f*H); r=np.where(m[y])[0]; xs.append((r.min()+r.max())/2)
    return np.median(xs)
fm = np.load('front_mask.npy'); fc,fs = L['front']; FH=fs-fc; fcx=leg_center(fm,fc,FH)
tiles=[]
for k in ['s0','s1','s10','q0']:
    m = np.load(k+'_mask.npy'); c,s=L[k]; H=s-c; cx=leg_center(m,c,H)
    sc = FH/H
    im = Image.fromarray((m*255).astype(np.uint8))
    im = im.resize((int(m.shape[1]*sc), int(m.shape[0]*sc)), Image.NEAREST)
    mm = np.asarray(im)>0
    # place so that crown->fc, cx->fcx
    out = np.zeros_like(fm)
    oy = int(fc - c*sc); ox = int(fcx - cx*sc)
    h,w = mm.shape
    for y in range(h):
        ty=y+oy
        if 0<=ty<out.shape[0]:
            x0=max(0,ox); x1=min(out.shape[1], ox+w)
            out[ty,x0:x1]=mm[y,x0-ox:x1-ox]
    rgb = np.full(fm.shape+(3,),255,np.uint8)
    rgb[fm & ~out]=(0,160,255)   # front only: blue
    rgb[out & ~fm]=(255,60,60)   # candidate only: red
    rgb[out & fm]=(150,150,150)
    tiles.append(Image.fromarray(rgb).resize((fm.shape[1]//3, fm.shape[0]//3)))
W=sum(t.width for t in tiles); sheet=Image.new('RGB',(W,tiles[0].height),'white')
x=0
for t in tiles: sheet.paste(t,(x,0)); x+=t.width
sheet.save('overlay_all.png'); print(sheet.size)
