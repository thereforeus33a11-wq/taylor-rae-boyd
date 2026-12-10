import sys; sys.path.insert(0,'.')
from mask import *
from PIL import Image, ImageDraw, ImageOps
S=sys.argv[1]; kind=sys.argv[2]; out=sys.argv[3]
H=2000  # target crown-sole height
top=60
specs=[('front',f'{S}/fix14/front/{kind}_v14.png',False),('back mirrored',f'{S}/fix14/back/{kind}_v14.png',True),('herleft',f'{S}/fix14/herleft/{kind}_v14.png',False)]
panels=[]
info={}
for name,p,mir in specs:
    im=Image.open(p).convert('RGB')
    a=np.asarray(im).astype(np.int16)
    m=figmask(a); w=m.sum(1)
    crown=int(np.where(w>100)[0][0])
    # sole from bare image always
    bp=p.replace(kind+'_v14','bare_v14'); mb=figmask(load(bp)); sole=int(np.where(mb.any(1))[0][-1])
    if mir: im=ImageOps.mirror(im)
    s=H/(sole-crown)
    im2=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    cy=crown*s
    panels.append((name,im2,cy,s,crown,sole))
    info[name]=(crown,sole,s)
    print(name,'crown',crown,'sole',sole,'scale',round(s,4))
PW=900
W=Image.new('RGB',(PW*len(panels),H+top+120),(202,202,202))
for i,(name,im2,cy,s,crown,sole) in enumerate(panels):
    # center figure horizontally: use mask center
    mm=figmask(np.asarray(im2).astype(np.int16)); 
    # center on the crotch/torso: use median of mask cols in rows 40-50% of figure
    r0=int(cy+0.42*H); r1=int(cy+0.47*H)
    cols=np.where(mm[r0:r1].any(0))[0]; cx=(cols[0]+cols[-1])/2
    if 'herleft' in name: cx=np.where(mm[int(cy+0.3*H):int(cy+0.35*H)].any(0))[0].mean()
    crop=im2.crop((int(cx-PW/2),0,int(cx+PW/2),im2.height))
    W.paste(crop,(i*PW,int(round(top-cy))))
    print(name,'cx',cx)
d=ImageDraw.Draw(W)
for f in np.arange(0,1.0001,0.05):
    y=top+f*H; col=(255,0,255) if abs(f*20-round(f*20))<1e-6 and round(f*20)%2==0 else (0,140,255)
    d.line([(0,y),(W.width,y)],fill=col,width=1); d.text((2,y-12),f'{f*100:.0f}%',fill=(0,0,0))
for i,(name,*_ ) in enumerate(panels): d.text((i*PW+20,top+H+40),name,fill=(0,0,0))
W.save(out)
print(W.size)
