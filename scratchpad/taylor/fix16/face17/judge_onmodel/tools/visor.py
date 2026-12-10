import sys; sys.path.insert(0,'tools'); from crops import *
import numpy as np
from scipy import ndimage as nd
def redmask(a):
    r,g,b=[a[...,i].astype(int) for i in range(3)]
    return (r>100)&(r-g>60)&(r-b>45)&(g<120)
def meas(name,a,box,axis):
    sub=a[box[1]:box[3],box[0]:box[2]]
    m=redmask(sub)
    lab,n=nd.label(m); s=nd.sum(m,lab,range(1,n+1)); i=np.argmax(s)+1; m=lab==i
    m=nd.binary_closing(m,iterations=3); m=nd.binary_fill_holes(m)
    ys,xs=np.nonzero(m)
    x0,x1=xs.min()+box[0],xs.max()+box[0]
    col=m[:,int(axis-box[0])]; cy=np.nonzero(col)[0]
    top,bot=cy.min()+box[1],cy.max()+box[1]
    print(f'{name:10s} visor x {x0}-{x1} w={x1-x0+1} axis top {top} bot {bot} h={bot-top+1} ymin {ys.min()+box[1]} ymax {ys.max()+box[1]} area {m.sum()}')
    return dict(x0=x0,x1=x1,top=top,bot=bot)
if __name__=='__main__':
    a=np.array(Image.open(U+'/7570699c-image.png').convert('RGB'))
    meas('OG7570',a,(560,180,1040,420),794)
    for n in ['v14','v15face','A','B','C']:
        for k in ['clothed']:
            a=np.array(Image.open(src[n].format(k=k)).convert('RGB'))
            meas(n+'_'+k,a,(600,60,1000,260),800)
