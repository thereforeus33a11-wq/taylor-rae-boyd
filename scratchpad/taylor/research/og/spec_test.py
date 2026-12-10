import glob, numpy as np
from PIL import Image
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def energy(name, box):
    im=np.asarray(Image.open(glob.glob(U+name+'*')[0]).convert('L').crop(box)).astype(float); im=im[:im.shape[0]//2*2,:im.shape[1]//2*2]
    im-=im.mean()
    F=np.abs(np.fft.fftshift(np.fft.fft2(im*np.outer(np.hanning(im.shape[0]),np.hanning(im.shape[1])))))**2
    h,w=F.shape; yy,xx=np.mgrid[-h//2:h-h//2,-w//2:w-w//2]
    r=np.sqrt((yy/(h/2))**2+(xx/(w/2))**2)
    tot=F[r<=1].sum()
    out=[]
    for c in [1/6,1/3,0.5,2/3]:
        out.append(F[(r>c)&(r<=1)].sum()/tot)
    return out
for name,box in [('9a2d88df',(300,1600,1700,2700)),('9a2d88df',(1500,350,2450,1700)),('f0e82b9e',(1200,1200,2400,2500)),('33a7fbe2',(0,0,828,1454)),('33a7fbe2',(100,533,566,900)),('dbcb6747',(0,0,1502,860)),('3401617f',(0,0,1054,926)),('6df88b20',(0,0,1098,1500)),('7570699c',(0,0,1584,830))]:
    print(name,box,['%.5f'%e for e in energy(name,box)])
