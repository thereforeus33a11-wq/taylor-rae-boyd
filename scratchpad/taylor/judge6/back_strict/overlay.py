import numpy as np
from PIL import Image, ImageFilter
exec(open('meas.py').read().split('for k,f')[0])
tops={'front':(10,2414),'s0':(26,2436),'s1':(36,2406),'s10':(30,2427),'q0':(16,1962)}
mids={'front':799,'s0':826,'s1':820,'s10':816,'q0':710}
bg=np.array([202,202,202])
def mask(im): return np.abs(im-bg).sum(2)>30
fim=np.asarray(Image.open(files['front']).convert('RGB')).astype(int)
fm=mask(fim)
# mirror front horizontally around its mid for back view comparison
fm_m=fm[:, ::-1]
fmid_m=fim.shape[1]-1-mids['front']
fe=Image.fromarray((fm_m*255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)
fe=np.asarray(fe)>0
ft,fb=tops['front'];FH=fb-ft
outs=[]
for k in ['s0','s1','s10','q0']:
    im=Image.open(files[k]).convert('RGB')
    t,b=tops[k];H=b-t
    s=FH/H
    im2=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    a=np.asarray(im2).copy()
    # place on canvas of front size aligned: sole bottom & mid x
    can=np.full((fim.shape[0]+100,fim.shape[1]+200,3),202,np.uint8)
    ox=int(fmid_m+100-mids[k]*s); oy=int(fb-b*s)
    h2,w2=a.shape[:2]
    y0=max(0,oy);x0=max(0,ox)
    can[y0:oy+h2, x0:ox+w2]=a[y0-oy:, x0-ox:][:can.shape[0]-y0,:can.shape[1]-x0]
    ys,xs=np.where(fe)
    can[ys,xs+100]=[255,0,0]
    can[ys+1 if False else ys, np.clip(xs+101,0,can.shape[1]-1)]=[255,0,0]
    Image.fromarray(can).save(f'ov_{k}.png')
    Image.fromarray(can).crop((300,850,1500,1500)).resize((1200,650)).save(f'ov_{k}_hips.png')
    outs.append(Image.fromarray(can).resize((can.shape[1]//3,can.shape[0]//3)))
W=sum(o.width for o in outs);Hh=outs[0].height
sheet=Image.new('RGB',(W,Hh))
x=0
for o in outs: sheet.paste(o,(x,0)); x+=o.width
sheet.save('ov_sheet.png')
