"""gluteal fold apex: fade the rim-light band into occluded skin within ~9 px of the crease end (both images)"""
from common import *
def fix(src,dst):
    im=load(src).astype(np.float32); L=lum(im)
    ax,ay=966.0,1297.0
    d=np.hypot(xx-ax,yy-ay)
    disc=d<11
    left=np.zeros(L.shape,bool)
    for y in range(1280,1316):
        xs=[x for x in range(955,990) if L[y,x]<60]
        if xs: left[y,:xs[0]]=True
    rim=disc&left&(im[...,2]>im[...,0]*0.72)&(L>95)
    skin=box(940,1280,975,1316)&(im[...,0]-im[...,2]>60)&(L>110)
    F=harmonic_fill(im,rim,skin,iters=300)
    F=F*0.93   # occluded: a touch darker than the open skin
    w=np.clip((10.5-d)/7,0,1)*0.85
    out=im.copy()
    out[rim]=(im*(1-w[...,None])+F*w[...,None])[rim]
    save(out,dst)
fix('w/m20_b.png','w/m21_b.png'); fix('w/m17_c.png','w/m21_c.png')
