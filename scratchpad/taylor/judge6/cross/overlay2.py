import numpy as np
from PIL import Image
exec(open('overlay.py').read().split('f=norm_mask')[0])
def ov(k1,f1,k2,f2,name):
    a=norm_mask(k1,f1); b=norm_mask(k2,f2)
    out=np.full(a.shape+(3,),230,np.uint8)
    out[a&~b]=(220,40,40); out[b&~a]=(40,160,40); out[a&b]=(120,120,120)
    Image.fromarray(out).crop((450,0,1550,2528)).resize((550,1264)).save(name)
ov('hl10',True,'hr1',False,'ov_hl10_hr1.png')
ov('hl10',True,'hrp0',False,'ov_hl10_hrp0.png')
ov('hl1',True,'hr1',False,'ov_hl1_hr1.png')
a=Image.open('ov_hl10_hr1.png');b=Image.open('ov_hl10_hrp0.png');c=Image.open('ov_hl1_hr1.png')
o=Image.new('RGB',(a.width*3+40,a.height),(255,255,255));o.paste(a,(0,0));o.paste(b,(a.width+20,0));o.paste(c,(2*a.width+40,0));o.save('ov_sides.png')
