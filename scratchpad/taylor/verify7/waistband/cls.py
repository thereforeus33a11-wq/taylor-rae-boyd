import sys
from PIL import Image
import numpy as np
def classify(a):
    a=a.astype(float); r,g,b=a[...,0],a[...,1],a[...,2]
    lum=0.3*r+0.59*g+0.11*b
    gr=g/np.maximum(r,1)
    out=np.zeros(a.shape,np.uint8)
    skin=(r>b+25)&(lum>70)
    tan=skin&(gr<=0.72)
    pale=skin&(gr>=0.78)&(gr<0.88)
    mid=skin&(gr>0.72)&(gr<0.78)
    hair=skin&(gr>=0.88)
    out[tan]=(150,60,30); out[pale]=(255,235,150); out[mid]=(255,0,255); out[hair]=(0,200,0)
    out[~skin]=(np.stack([lum]*3,-1)[~skin]*0.4).astype(np.uint8)
    return out
if __name__=='__main__':
    f,x0,y0,x1,y1,s,name=sys.argv[1:8]
    x0,y0,x1,y1,s=map(int,(x0,y0,x1,y1,s))
    a=np.asarray(Image.open(f).convert('RGB'))[y0:y1,x0:x1]
    c=classify(a)
    im=Image.fromarray(c); im.resize((im.width*s,im.height*s),Image.NEAREST).save(name)
    raw=Image.fromarray(a); raw.resize((raw.width*s,raw.height*s),Image.NEAREST).save(name.replace('.png','_raw.png'))
