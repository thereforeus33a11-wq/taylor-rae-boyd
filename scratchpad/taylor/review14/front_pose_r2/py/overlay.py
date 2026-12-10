import sys; sys.path.insert(0,'.')
from mask import *
from PIL import Image, ImageDraw
S=sys.argv[1]; kind=sys.argv[2]; out=sys.argv[3]
H=2000; top=60; Wd=1100
def prep(v,mir,kind):
    a=load(f'{S}/fix14/{v}/{kind}_v14.png'); m=figmask(a)
    mb=figmask(load(f'{S}/fix14/{v}/bare_v14.png'))
    w=m.sum(1); crown=int(np.where(w>100)[0][0]); sole=int(np.where(mb.any(1))[0][-1])
    if mir: m=m[:,::-1]; a=a[:,::-1]
    s=H/(sole-crown)
    # center from legs at 50-53%
    rows=range(int(crown+0.53*(sole-crown)),int(crown+0.56*(sole-crown)))
    cs=[]
    for y in rows:
        xs=np.where(m[y])[0]; cs.append((xs[0]+xs[-1])/2)
    cx=np.mean(cs)
    M=np.float32([[s,0,Wd/2-cx*s],[0,s,top-crown*s]])
    mm=cv2.warpAffine(m.astype(np.uint8)*255,M,(Wd,H+top+100),flags=cv2.INTER_LINEAR)
    im=cv2.warpAffine(a.astype(np.uint8),M,(Wd,H+top+100),flags=cv2.INTER_AREA,borderValue=(202,202,202))
    return mm>127, im
f,fi=prep('front',False,kind); b,bi=prep('back',True,kind)
o=np.zeros(f.shape+(3,),np.uint8)+40
o[f&~b]=(255,60,60); o[b&~f]=(60,220,255); o[f&b]=(200,200,200)
O=Image.fromarray(o); d=ImageDraw.Draw(O)
for p in range(0,101,5):
    y=top+p/100*H; d.line([(0,y),(Wd,y)],fill=(255,0,255) if p%10==0 else (0,120,255)); d.text((2,y-11),f'{p}%',fill=(255,255,255))
d.line([(Wd/2,0),(Wd/2,O.height)],fill=(255,255,0))
d.text((10,O.height-60),'red=front only, cyan=back mirrored only, grey=both',fill=(255,255,255))
O.save(out)
Image.fromarray(fi).save(out.replace('.png','_f.png')); Image.fromarray(bi).save(out.replace('.png','_b.png'))
