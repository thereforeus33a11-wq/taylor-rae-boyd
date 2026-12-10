from PIL import Image, ImageDraw, ImageOps
import numpy as np, sys
O=sys.argv[1]
views=[('front','fix14/front/%s_v14a.png',False),('back mirr','fix14/back/%s_v14a.png',True),('herleft v13','fix13/herleft/%s_v13.png',False),('herright','fix14/herright/%s_v14a.png',False)]
H=1000
def ext(a):
    bg=np.median(a[:20,:20].reshape(-1,3),0); d=np.abs(a.astype(int)-bg).max(2); m=d>40
    r=np.where(m.sum(1)>0)[0]; c=np.where(m.sum(0)>0)[0]; return r.min(),r.max(),c.min(),c.max()
for kind in ['clothed','bare']:
    tiles=[]
    for name,pat,mir in views:
        im=Image.open(pat%kind).convert('RGB')
        if mir: im=ImageOps.mirror(im)
        a=np.asarray(im); y0,y1,x0,x1=ext(a)
        # use clothed crown-sole for both kinds for consistency
        ac=np.asarray(Image.open(pat%'clothed').convert('RGB'))
        cy0,cy1,_,_=ext(ac)
        s=H/(cy1-cy0)
        cx=(x0+x1)/2
        crop=im.crop((int(cx-420/s*1.0),cy0-int(20/s),int(cx+420/s),cy1+int(20/s)))
        crop=crop.resize((840,H+40),Image.LANCZOS)
        tiles.append((name,crop))
    W=840*len(tiles); sh=Image.new('RGB',(W,H+70),'white')
    for i,(n,t) in enumerate(tiles): sh.paste(t,(i*840,30))
    d=ImageDraw.Draw(sh)
    for k in range(0,21):
        y=30+20+k*H/20
        d.line([(0,y),(W,y)],fill=(255,0,0) if k%5==0 else (0,120,255),width=1)
        d.text((2,y-10),'%d%%'%(k*5),fill=(0,0,0))
    for i,(n,t) in enumerate(tiles): d.text((i*840+40,8),n+' '+kind,fill=(0,0,0))
    sh.save(O+'/sheet_%s.png'%kind)
