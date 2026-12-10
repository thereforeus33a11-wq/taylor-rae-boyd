import numpy as np
from PIL import Image
exec(open('meas.py').read().split('for k,f')[0])
cg={'front':(94,2415),'hl10':(100,2403),'hl1':(97,2460),'hr1':(121,2386),'hrp0':(132,2414),'bk0':(92,2437),'bk1':(103,2408)}
H=2321
def norm_mask(k,flip=False):
    im=Image.open(files[k]).convert('RGB')
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    a=np.asarray(im).astype(int); bg=np.median(a[:20,:20].reshape(-1,3),axis=0)
    m=(np.abs(a-bg).sum(2)>40).astype(np.uint8)*255
    c,g=cg[k]; sc=H/(g-c)
    mi=Image.fromarray(m).resize((round(im.width*sc),round(im.height*sc)),Image.BILINEAR)
    top=round(c*sc-94)
    can=Image.new('L',(2000,2528),0); 
    mm=np.asarray(mi)
    # center by leg center at y 1600 front-equiv
    yy=1600+top
    cols=np.where(mm[yy]>128)[0]; cx=(cols.min()+cols.max())/2
    can.paste(mi,(round(1000-cx),-top))
    return np.asarray(can)>128
f=norm_mask('front',flip=True)
for k in ['bk0','bk1']:
    b=norm_mask(k)
    out=np.full(f.shape+(3,),230,np.uint8)
    out[f&~b]=(220,40,40)
    out[b&~f]=(40,160,40)
    out[f&b]=(120,120,120)
    Image.fromarray(out).crop((450,0,1550,2528)).resize((550,1264)).save(f'ov_{k}.png')
